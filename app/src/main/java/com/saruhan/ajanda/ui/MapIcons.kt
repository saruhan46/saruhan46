package com.saruhan.ajanda.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.HelpOutline
import androidx.compose.material.icons.automirrored.rounded.MenuBook
import androidx.compose.material.icons.automirrored.rounded.Send
import androidx.compose.material.icons.rounded.Autorenew
import androidx.compose.material.icons.rounded.Block
import androidx.compose.material.icons.rounded.BugReport
import androidx.compose.material.icons.rounded.Business
import androidx.compose.material.icons.rounded.Campaign
import androidx.compose.material.icons.rounded.CheckCircle
import androidx.compose.material.icons.rounded.Description
import androidx.compose.material.icons.rounded.Eco
import androidx.compose.material.icons.rounded.Factory
import androidx.compose.material.icons.rounded.Favorite
import androidx.compose.material.icons.rounded.Flag
import androidx.compose.material.icons.rounded.Flight
import androidx.compose.material.icons.rounded.Gavel
import androidx.compose.material.icons.rounded.Groups
import androidx.compose.material.icons.rounded.Home
import androidx.compose.material.icons.rounded.Hub
import androidx.compose.material.icons.rounded.Inventory2
import androidx.compose.material.icons.rounded.Label
import androidx.compose.material.icons.rounded.Lightbulb
import androidx.compose.material.icons.rounded.Palette
import androidx.compose.material.icons.rounded.Payments
import androidx.compose.material.icons.rounded.Person
import androidx.compose.material.icons.rounded.Public
import androidx.compose.material.icons.rounded.RocketLaunch
import androidx.compose.material.icons.rounded.School
import androidx.compose.material.icons.rounded.Science
import androidx.compose.material.icons.rounded.Star
import androidx.compose.material.icons.rounded.SwapHoriz
import androidx.compose.material.icons.rounded.ThumbUp
import androidx.compose.material.icons.rounded.Timer
import androidx.compose.material.icons.rounded.Verified
import androidx.compose.material.icons.rounded.Warning
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.unit.dp
import com.saruhan.ajanda.core.MapNode
import com.saruhan.ajanda.core.t
import java.util.Locale

/** A picture a branch can carry. [words] are the beginnings of words that suggest it. */
class MapIcon(val key: String, private val text: String, val image: ImageVector, words: String) {
    val label get() = t(text)
    val words = words.split(' ')
}

@Suppress("DEPRECATION")
val MapIcons = listOf(
    MapIcon("time", "Süre", Icons.Rounded.Timer, "süre takvim geçerli zaman geçici raf saat"),
    MapIcon("block", "Yasak", Icons.Rounded.Block, "iptal askı yasak"),
    MapIcon("warning", "Uyarı", Icons.Rounded.Warning, "dikkat risk uyarı kaçırıl tehlike"),
    MapIcon("money", "Para", Icons.Rounded.Payments, "ücret bütçe fiyat ödeme maliyet para fatura satış"),
    MapIcon("law", "Kural", Icons.Rounded.Gavel, "kural yönetmelik mevzuat kanun karar itiraz talimat hukuk ceza"),
    MapIcon("document", "Belge", Icons.Rounded.Description, "belge dilekçe form rapor dosya paket evrak sözleşme taahhüt"),
    MapIcon("label", "Etiket", Icons.Rounded.Label, "etiket ticari marka"),
    MapIcon("science", "Deney", Icons.Rounded.Science, "deneme analiz laboratuvar kimyasal fizikokimyasal spesifikasyon reçete toksik ekotoksik kalıntı aktif teknik"),
    MapIcon("bug", "Böcek", Icons.Rounded.BugReport, "zararlı böcek insektisit pestisit biyolojik mikrobiyal"),
    MapIcon("plant", "Bitki", Icons.Rounded.Eco, "bitki yaprak ekstrakt meyve sebze tarım tarla baharat doğa çevre orman"),
    MapIcon("swap", "Değişim", Icons.Rounded.SwapHoriz, "değişiklik değişim devir devri"),
    MapIcon("renew", "Yenileme", Icons.Rounded.Autorenew, "yenile uzat süreç tekrar"),
    MapIcon("send", "Gönder", Icons.AutoMirrored.Rounded.Send, "başvuru gönder bildir"),
    MapIcon("factory", "Üretim", Icons.Rounded.Factory, "üretim üretici tesis imal fason fabrika"),
    MapIcon("world", "Dünya", Icons.Rounded.Public, "ithal ihraç ülke dünya internet"),
    MapIcon("box", "Kutu", Icons.Rounded.Inventory2, "ambalaj stok depo kutu ürün"),
    MapIcon("group", "Ekip", Icons.Rounded.Groups, "ekip kim kimler personel komisyon toplantı aile"),
    MapIcon("person", "Kişi", Icons.Rounded.Person, "uzman sorumlu yönetici müşteri kişi"),
    MapIcon("business", "Firma", Icons.Rounded.Business, "firma iştigal şirket bölge kurum kuruluş"),
    MapIcon("approved", "Onay", Icons.Rounded.Verified, "ruhsat onay yetki koruma kalite"),
    MapIcon("check", "Tamam", Icons.Rounded.CheckCircle, "sonuç tamam bitti"),
    MapIcon("question", "Soru", Icons.AutoMirrored.Rounded.HelpOutline, "hangi nasıl neden soru kaç"),
    MapIcon("idea", "Fikir", Icons.Rounded.Lightbulb, "fikir öneri yaratıcı yenilik düşün"),
    MapIcon("flag", "Hedef", Icons.Rounded.Flag, "hedef amaç önce"),
    MapIcon("like", "Beğeni", Icons.Rounded.ThumbUp, "tavsiye beğen olumlu avantaj"),
    MapIcon("campaign", "Duyuru", Icons.Rounded.Campaign, "pazarlama duyuru reklam sosyal tanıtım basın"),
    MapIcon("art", "Tasarım", Icons.Rounded.Palette, "tasarım logo görsel renk sanat"),
    MapIcon("school", "Eğitim", Icons.Rounded.School, "eğitim sınav ders okul"),
    MapIcon("book", "Kitap", Icons.AutoMirrored.Rounded.MenuBook, "kitap kaynak okuma not genel"),
    MapIcon("rocket", "Roket", Icons.Rounded.RocketLaunch, "proje lansman başla hız gelecek"),
    MapIcon("travel", "Seyahat", Icons.Rounded.Flight, "tatil seyahat gezi uçuş"),
    MapIcon("home", "Ev", Icons.Rounded.Home, "evim taşınma"),
    MapIcon("heart", "Kalp", Icons.Rounded.Favorite, "sağlık sevgi spor"),
    MapIcon("star", "Yıldız", Icons.Rounded.Star, "önemli özel"),
    MapIcon("hub", "Ağ", Icons.Rounded.Hub, "bağlantı"),
)

private val Turkish = Locale.forLanguageTag("tr")
private val suggestions = HashMap<String, String?>()

/** The icon the first telling word of [text] suggests. */
fun suggestedIcon(text: String): String? = suggestions.getOrPut(text) {
    // Notes in brackets, such as article numbers, say nothing about the subject.
    text.substringBefore('(').lowercase(Turkish).split(Regex("[^\\p{L}]+")).firstNotNullOfOrNull { word ->
        MapIcons.find { icon -> icon.words.any(word::startsWith) }?.key
    }
}

/** The icon to draw: the chosen one, none if [MapNode.icon] is empty, or else a suggestion. */
fun iconOf(node: MapNode, main: Boolean): String? =
    node.icon?.ifEmpty { null } ?: if (node.icon == null && (main || node.text.length <= 48)) suggestedIcon(node.text) else null

@Composable
fun IconDialog(node: MapNode, onPick: (String?) -> Unit, onDismiss: () -> Unit) {
    val scheme = MaterialTheme.colorScheme
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(t("Görsel seç")) },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    FilterChip(node.icon == null, { onPick(null) }, { Text(t("Otomatik")) })
                    FilterChip(node.icon == "", { onPick("") }, { Text(t("Görselsiz")) })
                }
                LazyVerticalGrid(
                    GridCells.Adaptive(52.dp), Modifier.heightIn(max = 360.dp),
                    horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    items(MapIcons, { it.key }) { icon ->
                        val picked = node.icon == icon.key
                        val color = branchColor(node.color)
                        Box(
                            Modifier.size(52.dp).clip(CircleShape).background(if (picked) color else scheme.surfaceContainerHighest)
                                .border(1.dp, color.copy(alpha = .5f), CircleShape).clickable { onPick(icon.key) },
                            Alignment.Center,
                        ) { Icon(icon.image, icon.label, tint = if (picked) onBranch else scheme.onSurface) }
                    }
                }
            }
        },
        confirmButton = { TextButton(onDismiss) { Text(t("Kapat")) } },
    )
}
