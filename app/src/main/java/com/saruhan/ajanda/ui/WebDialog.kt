package com.saruhan.ajanda.ui

import android.Manifest
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.Devices
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.saruhan.ajanda.core.t
import com.saruhan.ajanda.web.WebLink
import com.saruhan.ajanda.web.WebService
import kotlinx.coroutines.delay

/** Turns the web link on and shows where to go and what to type there. */
@Composable
fun WebDialog(web: WebLink, onDismiss: () -> Unit) {
    val context = LocalContext.current
    val scheme = MaterialTheme.colorScheme
    val port = web.port
    // The link works either way; the notification is how to see that it is on and turn it off from elsewhere.
    val askPermission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) {}
    val start = {
        if (Build.VERSION.SDK_INT >= 33) askPermission.launch(Manifest.permission.POST_NOTIFICATIONS)
        WebService.start(context)
    }
    var addresses by remember { mutableStateOf(emptyList<String>()) }
    LaunchedEffect(port) {
        // The tablet may join another network while this is open.
        while (true) { addresses = WebLink.addresses().mapNotNull { it.hostAddress }; delay(3000) }
    }
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(t("Web bağlantısı")) },
        text = {
            Column(
                Modifier.fillMaxWidth().verticalScroll(rememberScrollState()), Arrangement.spacedBy(14.dp), Alignment.CenterHorizontally,
            ) {
                Hud(if (port == null) 0f else 1f, 112.dp) { Icon(Icons.Rounded.Devices, null) }
                if (port == null) {
                    Text(
                        t("Bilgisayarınızdaki tarayıcıdan haritalara, görevlere ve notlara ulaşın, aynı işlemleri oradan da yapın.") + " " +
                            t("Bilgisayar bu cihazla aynı Wi-Fi ağında olmalı."),
                    )
                    Button({ start() }) { Text(t("Bağlantıyı aç")) }
                } else {
                    if (addresses.isEmpty()) Text(t("Wi-Fi bağlantısı bulunamadı. Bu cihazı bilgisayarla aynı ağa bağlayın."), color = scheme.error)
                    else {
                        Text(t("Bilgisayarın tarayıcısına bu adresi yazın"), color = scheme.onSurfaceVariant)
                        SelectionContainer {
                            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                                addresses.forEach { Text("http://$it:$port", style = MaterialTheme.typography.titleLarge, color = scheme.primary) }
                            }
                        }
                        Text(t("Sorulunca bu kodu girin"), color = scheme.onSurfaceVariant)
                        Text(
                            web.code.chunked(3).joinToString(" "), Modifier.glass().padding(24.dp, 10.dp),
                            style = MaterialTheme.typography.headlineLarge,
                        )
                    }
                    Text(
                        if (web.browsers > 0) t("{0} pencere bağlı", web.browsers) else t("Şu an bağlı pencere yok"),
                        style = MaterialTheme.typography.titleMedium,
                    )
                    Text(
                        t("Yalnızca güvendiğiniz bir ağda açın; ağdaki trafik şifreli değildir. Bir saat kullanılmazsa kendiliğinden kapanır."),
                        style = MaterialTheme.typography.bodySmall, color = scheme.onSurfaceVariant, textAlign = TextAlign.Center,
                    )
                    OutlinedButton({ WebService.stop(context) }) { Text(t("Bağlantıyı kapat")) }
                }
                if (web.hasBrowsers) TextButton({ web.forgetAll() }) { Text(t("Tanınan tarayıcıları unut")) }
            }
        },
        confirmButton = { TextButton(onDismiss) { Text(t("Tamam")) } },
    )
}
