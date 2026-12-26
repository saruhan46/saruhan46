package com.saruhan.ajanda.ui

import android.net.Uri
import android.util.Log
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.saruhan.ajanda.data.Repository
import java.io.IOException
import java.time.LocalDate
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch

@Composable
fun SettingsDialog(repo: Repository, settings: Settings, onRestored: () -> Unit, onWeb: () -> Unit, onDismiss: () -> Unit) {
    val resolver = LocalContext.current.contentResolver
    val scope = rememberCoroutineScope()
    var message by remember { mutableStateOf<String?>(null) }
    var restoring by remember { mutableStateOf<Uri?>(null) }

    fun run(success: String, failure: String, work: suspend () -> Unit) = scope.launch {
        message = try {
            work()
            success
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Log.w("Ajanda", failure, e)
            failure
        }
    }

    val export = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/json")) { uri ->
        if (uri != null) run("Yedek kaydedildi.", "Yedek kaydedilemedi. Başka bir klasör deneyin.") {
            (resolver.openOutputStream(uri, "wt") ?: throw IOException("No stream")).use { repo.exportTo(it) }
        }
    }
    val import = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { restoring = it }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Ayarlar") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(16.dp)) {
                Choice("Tema", ThemeChoice.entries, settings.theme, { it.label }) { settings.theme = it }
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Web bağlantısı", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    OutlinedButton(onWeb) { Text("Bilgisayardan bağlan") }
                }
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Yedekleme", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text("Verileriniz yalnızca bu cihazda durur. Arada bir yedek alıp başka bir yerde saklayın.")
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        FilledTonalButton({ export.launch("ajanda-${LocalDate.now()}.json") }) { Text("Yedek al") }
                        OutlinedButton({ import.launch(arrayOf("*/*")) }) { Text("Geri yükle") }
                    }
                    message?.let { Text(it, color = MaterialTheme.colorScheme.primary) }
                }
            }
        },
        confirmButton = { TextButton(onDismiss) { Text("Kapat") } },
    )

    restoring?.let { uri ->
        ConfirmDialog(
            "Yedek geri yüklensin mi?", "Uygulamadaki her şey silinip yerine yedektekiler gelir.", "Geri yükle",
            { restoring = null },
        ) {
            run("Yedek geri yüklendi.", "Bu dosya okunamadı. Verileriniz değişmedi.") {
                (resolver.openInputStream(uri) ?: throw IOException("No stream")).use { repo.importFrom(it) }
                onRestored()
            }
        }
    }
}
