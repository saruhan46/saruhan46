package com.saruhan.ajanda.ui

import android.app.Application
import androidx.compose.ui.test.hasTestTag
import androidx.compose.ui.test.onAllNodesWithContentDescription
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.github.takahirom.roborazzi.captureScreenRoboImage
import com.saruhan.ajanda.AjandaApp
import com.saruhan.ajanda.MainActivity
import com.saruhan.ajanda.core.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.time.LocalDate
import kotlin.math.sin

/** Pictures for looking at, written by `./gradlew recordRoborazziDebug`; they assert only that screens open. */
@RunWith(AndroidJUnit4::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
abstract class Screens(private val name: String, private val theme: ThemeChoice) {
    @get:Rule val rule = createAndroidComposeRule<MainActivity>()
    private val app get() = ApplicationProvider.getApplicationContext<Application>() as AjandaApp

    @OptIn(com.github.takahirom.roborazzi.ExperimentalRoborazziApi::class)
    private fun shot(screen: String) {
        rule.waitForIdle()
        captureScreenRoboImage("build/screens/$name-$screen.png")
    }

    private fun until(text: String) =
        rule.waitUntil(10_000) { rule.onAllNodesWithText(text).fetchSemanticsNodes().isNotEmpty() }

    private fun wave(page: Page, n: Long, y: Float, color: Int, highlighter: Boolean = false) = Stroke(
        pageId = page.id, position = n, color = color, width = 2.6f, highlighter = highlighter,
        points = encodePoints(List(120) { InkPoint(60f + it * 3.2f, y + if (highlighter) 0f else 22 * sin(it / 6f), .3f + .5f * (it % 30) / 30f) }),
    )

    private fun seed() {
        val repo = app.repository
        val today = LocalDate.now().toEpochDay()
        val offer = Task(title = "Teklif dosyasını gönder", day = today, priority = Priority.HIGH, reminderMinute = 14 * 60 + 30)
        listOf(
            offer, Task(title = "Toplantı notlarını temize çek", day = today, status = Status.DONE),
            Task(title = "Market alışverişi", day = today), Task(title = "Faturayı öde", day = today - 2),
            Task(title = "Sunum taslağı", day = today + 1, status = Status.DOING), Task(title = "Diş hekimi randevusu", day = today + 6, reminderMinute = 600),
            Task(title = "Kitap listesini güncelle"),
        ).forEach(repo::save)
        val journal = Page.journal(today)
        repo.save(journal.copy(text = "Sabah yürüyüşü iyi geldi.\nÖğleden sonra teklif için son okuma yapılacak."))
        repo.changeInk(journal, InkChange(listOf(wave(journal, 1, 180f, 1), wave(journal, 2, 250f, 0), wave(journal, 3, 330f, 4, true))))
        val book = Notebook(title = "Proje notları", color = 2)
        repo.save(book); repo.save(Notebook(title = "Okuma günlüğü", color = 1))
        val page = Page(notebookId = book.id, title = "Açılış fikirleri", text = "Müşteriyle ilk görüşme\n1.\u00A0Bütçe\n      1.1.\u00A0Reklam\n      1.2.\u00A0Baskı\n2.\u00A0Takvim\n• Salon\n      ◦ Ses düzeni", paper = Paper.DOTTED)
        repo.save(page); repo.save(Page(notebookId = book.id, text = "Haftalık değerlendirme"))
        val map = repo.createMap("Yeni ürün lansmanı")
        val e = MapEditor(listOf(MapNode(mapId = map.id, parentId = null, text = map.title))) { NodeSize(40f + 8f * it.text.length.coerceAtMost(28), 43f) }
        for ((branch, kids) in listOf(
            "Pazarlama" to listOf("Sosyal medya takvimi", "Basın bülteni", "Açılış fikirleri"), "Bütçe" to listOf("Reklam", "Teklif dosyasını gönder"),
            "Tasarım" to listOf("Logo", "Ambalaj denemeleri ve baskı provası için uzun bir açıklama"), "Ekip" to listOf("Görev dağılımı", "İşe alım"),
        )) {
            val id = e.addChild(e.root.id, branch)
            kids.forEach { kid ->
                val k = e.addChild(id, kid)
                if (kid == offer.title) e.setLink(k, offer.id, null)
                if (kid == page.title) e.setLink(k, null, page.id)
            }
            if (branch == "Ekip") e.toggle(id)
        }
        repo.saveMap(map, e.nodes)
        repo.createMap("Tatil planı")
        val folder = MapFolder(title = "BKÜ başvuruları", color = 4); repo.save(folder); repo.save(MapFolder(title = "Eski sürümler", parentId = folder.id, color = 3))
        listOf("Ruhsat başvurusu", "İstigal izni").forEach { name ->
            val m = repo.createMap(name, folder.id)
            val f = MapEditor(listOf(MapNode(mapId = m.id, parentId = null, text = name))) { NodeSize(140f, 43f) }
            repeat(6) { f.addChild(f.root.id, "Madde ${it + 1}") }
            repo.saveMap(m, f.nodes)
        }
    }

    @Test fun all() {
        app.settings.theme = theme
        seed()
        until("2 görev kaldı")
        if (name == "telefon") {
            // No room for it below; it is in the settings.
            rule.onNodeWithText("Ayarlar").performClick(); until("Bilgisayardan bağlan"); shot("0-ayarlar")
            rule.onNodeWithText("Bilgisayardan bağlan").performClick()
        } else rule.onNodeWithContentDescription("Web bağlantısı").performClick()
        until("Bağlantıyı aç"); app.web.start(); until("Şu an bağlı pencere yok"); shot("0-web"); app.web.stop()
        rule.onNodeWithText("Tamam").performClick()
        rule.waitUntil(10_000) { rule.onAllNodes(hasTestTag("page")).fetchSemanticsNodes().isNotEmpty() }
        shot("1-bugun")
        // Under Robolectric any text field in a Material dialog never settles on a screen this narrow, so not there.
        val dialogs = name != "telefon"
        if (dialogs) {
            rule.onAllNodesWithText("Market alışverişi")[0].performClick(); until("Kaydet"); shot("2-gorev")
            rule.onNodeWithText("Vazgeç").performClick()
        }
        rule.onNodeWithText("Harita").performClick(); until("Tatil planı"); shot("3-haritalar")
        rule.onNodeWithText("BKÜ başvuruları").performClick(); until("Ruhsat başvurusu"); shot("3-klasor")
        rule.onNodeWithContentDescription("Ruhsat başvurusu haritası için işlemler").performClick()
        rule.onNodeWithText("Klasöre taşı").performClick(); until("Şu an burada"); shot("3-tasi")
        rule.onNodeWithText("Vazgeç").performClick()
        rule.onNodeWithContentDescription("Üst klasöre dön").performClick(); until("Yeni ürün lansmanı")
        rule.onNodeWithText("Yeni ürün lansmanı").performClick()
        rule.waitUntil(10_000) { rule.onAllNodes(hasTestTag("map")).fetchSemanticsNodes().isNotEmpty() }
        rule.waitForIdle()
        shot("4-harita")
        rule.onNodeWithText("Bugün").performClick(); until("2 görev kaldı")
        rule.waitUntil(10_000) { rule.onAllNodes(hasTestTag("page")).fetchSemanticsNodes().isNotEmpty() }
        shot("1-bugun")
        if (dialogs) {
            rule.onAllNodesWithText("Teklif dosyasını gönder")[0].performClick(); until("Kaydet")
            rule.waitUntil(10_000) { rule.onAllNodesWithContentDescription("Haritada göster").fetchSemanticsNodes().isNotEmpty() }
            rule.onNodeWithContentDescription("Haritada göster").performClick(); until("Göreve git")
            rule.onNodeWithText("Alt dal").performClick(); shot("5-dal")
        }
        rule.onNodeWithText("Plan").performClick(); until("Hafta"); shot("6-hafta")
        rule.onNodeWithText("Ay").performClick(); shot("7-ay")
        rule.onNodeWithText("Pano").performClick(); shot("8-pano")
        rule.onNodeWithText("Notlar").performClick(); until("Okuma günlüğü"); shot("9-defterler")
        rule.onNodeWithText("Proje notları").performClick(); until("Sayfa ekle"); Thread.sleep(300); shot("a-defter")
    }
}

@Config(qualifiers = "tr-w1067dp-h711dp-land-xhdpi")
class LandscapeLight : Screens("yatay", ThemeChoice.LIGHT)

@Config(qualifiers = "tr-w711dp-h1067dp-port-xhdpi")
class PortraitDark : Screens("dikey", ThemeChoice.DARK)

@Config(qualifiers = "tr-w393dp-h851dp-port-xxhdpi")
class PhoneDark : Screens("telefon", ThemeChoice.DARK)

/** The same few screens in every language, for texts that do not fit. */
@RunWith(AndroidJUnit4::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
abstract class LanguageScreens(private val name: String) {
    @get:Rule val rule = createAndroidComposeRule<MainActivity>()

    @OptIn(com.github.takahirom.roborazzi.ExperimentalRoborazziApi::class)
    @Test fun all() {
        val app = ApplicationProvider.getApplicationContext<Application>() as AjandaApp
        val today = LocalDate.now().toEpochDay()
        app.repository.save(Task(title = "Teklif", day = today, priority = Priority.HIGH, reminderMinute = 870))
        app.repository.save(Task(title = "Fatura", day = today - 1))
        app.repository.save(MapFolder(title = "BKÜ", color = 4)); app.repository.createMap("Plan 2027")
        for (lang in Lang.entries - Lang.TURKISH) {
            rule.runOnUiThread { app.settings.language = lang; rule.activity.recreate() }
            fun shot(screen: String) { rule.waitForIdle(); captureScreenRoboImage("build/screens/dil-$name-${lang.code}-$screen.png") }
            // A screen may have the same word on a button of its own.
            fun open(section: Section) = rule.onNode(androidx.compose.ui.test.hasText(section.label) and androidx.compose.ui.test.isSelectable()).performClick()
            open(Section.TODAY)
            rule.waitUntil(10_000) { rule.onAllNodes(hasTestTag("page")).fetchSemanticsNodes().isNotEmpty() }
            shot("bugun")
            open(Section.MAP); rule.waitUntil(10_000) { rule.onAllNodesWithText("BKÜ").fetchSemanticsNodes().isNotEmpty() }; shot("harita")
            open(Section.PLAN); shot("plan")
            if (name == "telefon") rule.onNodeWithText(com.saruhan.ajanda.core.t("Ayarlar")).performClick()
            else rule.onNodeWithContentDescription(com.saruhan.ajanda.core.t("Ayarlar")).performClick()
            shot("ayarlar")
            rule.onNodeWithText(com.saruhan.ajanda.core.t("Kapat")).performClick()
        }
    }
}

@Config(qualifiers = "tr-w1067dp-h711dp-land-mdpi") class LanguagesTablet : LanguageScreens("tablet")
@Config(qualifiers = "tr-w393dp-h851dp-port-mdpi") class LanguagesPhone : LanguageScreens("telefon")
