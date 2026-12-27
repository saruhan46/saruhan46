package com.saruhan.ajanda.ui

import android.net.Uri
import android.util.Log
import androidx.activity.compose.LocalActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.Check
import androidx.compose.material.icons.rounded.Translate
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.Icon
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
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.saruhan.ajanda.core.Lang
import com.saruhan.ajanda.core.t
import com.saruhan.ajanda.data.Repository
import java.io.IOException
import java.time.LocalDate
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch

@Composable
fun SettingsDialog(repo: Repository, settings: Settings, onRestored: () -> Unit, onWeb: () -> Unit, onDismiss: () -> Unit) {
    val resolver = LocalContext.current.contentResolver
    val activity = LocalActivity.current
    val scope = rememberCoroutineScope()
    var message by remember { mutableStateOf<String?>(null) }
    var privacy by remember { mutableStateOf(false) }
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
        if (uri != null) run(t("Yedek kaydedildi."), t("Yedek kaydedilemedi. Başka bir klasör deneyin.")) {
            (resolver.openOutputStream(uri, "wt") ?: throw IOException("No stream")).use { repo.exportTo(it) }
        }
    }
    val import = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { restoring = it }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(t("Ayarlar")) },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(16.dp)) {
                Choice(t("Tema"), ThemeChoice.entries, settings.theme, { it.label }) { settings.theme = it }
                LanguageChoice(settings.language) { settings.language = it; activity?.recreate() }
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text(t("Web bağlantısı"), style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    OutlinedButton(onWeb) { Text(t("Bilgisayardan bağlan")) }
                }
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text(t("Yedekleme"), style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text(t("Verileriniz yalnızca bu cihazda durur. Arada bir yedek alıp başka bir yerde saklayın."))
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        FilledTonalButton({ export.launch("ajanda-${LocalDate.now()}.json") }) { Text(t("Yedek al")) }
                        OutlinedButton({ import.launch(arrayOf("*/*")) }) { Text(t("Geri yükle")) }
                    }
                    message?.let { Text(it, color = MaterialTheme.colorScheme.primary) }
                }
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text(t("Gizlilik"), style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    OutlinedButton({ privacy = true }) { Text(t("Gizlilik metnini oku")) }
                }
            }
        },
        confirmButton = { TextButton(onDismiss) { Text(t("Kapat")) } },
    )

    if (privacy) AlertDialog(
        { privacy = false }, { TextButton({ privacy = false }) { Text(t("Kapat")) } },
        title = { Text(t("Gizlilik")) },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Text(t("Ajanda hiçbir kişisel veri toplamaz; geliştiriciye ya da başka birine veri göndermez. Hesap, reklam ve izleme yoktur."))
                Text(t("Yazdığınız her şey bu cihazda durur. Uygulamayı kaldırırsanız silinir; yedek dosyasını nereye kaydedeceğinizi siz seçersiniz."))
                Text(t("İnternet izni yalnızca web bağlantısı içindir: siz açtığınızda uygulamayı aynı ağdaki tarayıcınızda gösterir. Bildirim izni hatırlatmalar içindir."))
            }
        },
    )

    restoring?.let { uri ->
        ConfirmDialog(
            t("Yedek geri yüklensin mi?"), t("Uygulamadaki her şey silinip yerine yedektekiler gelir."), t("Geri yükle"),
            { restoring = null },
        ) {
            run(t("Yedek geri yüklendi."), t("Bu dosya okunamadı. Verileriniz değişmedi.")) {
                (resolver.openInputStream(uri) ?: throw IOException("No stream")).use { repo.importFrom(it) }
                onRestored()
            }
        }
    }
}

@Composable
private fun LanguageChoice(current: Lang, onPick: (Lang) -> Unit) {
    var open by remember { mutableStateOf(false) }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text(t("Dil"), style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
        Box {
            // The sign helps anyone who cannot read the language it is in.
            OutlinedButton({ open = true }) {
                Icon(Icons.Rounded.Translate, null, Modifier.padding(end = 8.dp))
                Text(current.title)
            }
            DropdownMenu(open, { open = false }) {
                Lang.entries.forEach { lang ->
                    DropdownMenuItem(
                        { Text(lang.title) }, { open = false; if (lang != current) onPick(lang) },
                        trailingIcon = { if (lang == current) Icon(Icons.Rounded.Check, null) },
                    )
                }
            }
        }
    }
}
