package com.saruhan.ajanda.ui

import android.app.Application
import android.os.SystemClock
import android.view.InputDevice
import android.view.MotionEvent
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.semantics.SemanticsProperties
import androidx.compose.ui.test.click
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performImeAction
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.test.performTextInput
import androidx.compose.ui.test.performTouchInput
import androidx.compose.ui.test.swipe
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.saruhan.ajanda.AjandaApp
import com.saruhan.ajanda.MainActivity
import com.saruhan.ajanda.core.Notebook
import com.saruhan.ajanda.core.Page
import com.saruhan.ajanda.core.Status
import com.saruhan.ajanda.core.decodePoints
import kotlinx.coroutines.runBlocking
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode

@RunWith(AndroidJUnit4::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(qualifiers = "tr-w1067dp-h711dp-land-xhdpi")
class AppTest {
    @get:Rule val rule = createAndroidComposeRule<MainActivity>()
    private val app get() = ApplicationProvider.getApplicationContext<Application>() as AjandaApp
    private fun tasks() = runBlocking { app.dao.allTasks() }
    private fun until(condition: () -> Boolean) = rule.waitUntil(10_000) { condition() }
    private fun shown(text: String) = rule.onAllNodesWithText(text).fetchSemanticsNodes().isNotEmpty()

    @Test fun `a quick task appears and can be finished`() {
        rule.onNodeWithText("Görev ekle").performTextInput("Süt al")
        rule.onNodeWithContentDescription("Görevi ekle").performClick()
        until { shown("1 görev kaldı") }
        rule.onNodeWithContentDescription("Bitti olarak işaretle").performClick()
        until { shown("Hepsi bitti") }
        assertEquals(Status.DONE, tasks().single().status)
    }

    @Test fun `a picked map file is added, and an unusable one is reported`() {
        rule.onNodeWithText("Harita").performClick()
        until { shown("Dosyadan ekle") }
        fun pick(content: String) {
            val file = java.io.File.createTempFile("harita", ".mm").apply { writeText(content); deleteOnExit() }
            rule.onNodeWithText("Dosyadan ekle").performClick()
            rule.waitForIdle()
            val request = org.robolectric.Shadows.shadowOf(rule.activity).nextStartedActivityForResult
            rule.runOnUiThread {
                org.robolectric.Shadows.shadowOf(rule.activity).receiveResult(
                    request.intent, android.app.Activity.RESULT_OK, android.content.Intent().setData(android.net.Uri.fromFile(file)),
                )
            }
        }
        pick("""<map version="1.0.1"><node TEXT="Ruhsat"><node TEXT="Belgeler"/></node></map>""")
        until { shown("Ruhsat") }
        pick("harita değil")
        until { shown("Dosya eklenemedi") }
        assertEquals(1, runBlocking { app.dao.allMaps().size })
    }

    @Test fun `maps are put in folders, and stay when the folder goes`() {
        val first = app.repository.createMap("İstigal izni"); val second = app.repository.createMap("Ruhsat")
        fun maps() = runBlocking { app.dao.allMaps() }
        fun name(text: String, confirm: String) { rule.onNodeWithText("Ad").performTextInput(text); rule.onNodeWithText(confirm).performClick() }
        rule.onNodeWithText("Harita").performClick()
        until { shown("Ruhsat") }
        // Into a folder made on the way.
        rule.onNodeWithContentDescription("İstigal izni haritası için işlemler").performClick()
        rule.onNodeWithText("Klasöre taşı").performClick()
        rule.onNodeWithText("Yeni klasöre").performClick(); name("BKÜ", "Oluştur ve taşı")
        until { shown("BKÜ") && !shown("İstigal izni") }
        rule.onNodeWithText("BKÜ").performClick()
        until { shown("İstigal izni") && !shown("Ruhsat") }
        rule.onNodeWithContentDescription("Diğer işlemler").performClick()
        rule.onNodeWithText("Mevcut haritaları getir").performClick()
        rule.onNodeWithText("Ruhsat").performClick(); rule.onNodeWithText("Getir").performClick()
        until { shown("Ruhsat") }
        assertEquals(1, maps().map { it.folderId }.toSet().size)
        // A map opened from the folder leads back to it.
        rule.onNodeWithText("Ruhsat").performClick()
        until { rule.onAllNodesWithTagCount("map") == 1 }
        rule.onNodeWithContentDescription("Haritalara dön").performClick()
        until { shown("BKÜ") && shown("İstigal izni") }
        rule.onNodeWithText("Yeni klasör").performClick(); name("Alt", "Oluştur")
        until { shown("Alt") }
        rule.onNodeWithText("Alt").performClick(); until { shown("Bu klasör boş") }
        rule.onNodeWithContentDescription("Üst klasöre dön").performClick(); until { shown("Ruhsat") }
        rule.onNodeWithContentDescription("Diğer işlemler").performClick()
        rule.onNodeWithText("Klasörü sil").performClick(); rule.onNodeWithText("Sil").performClick()
        until { shown("Haritalar") && shown("Alt") && shown("Ruhsat") }
        assertEquals(setOf(first.id, second.id), maps().map { it.id }.toSet()); assertTrue(maps().all { it.folderId == null })
    }

    @Test fun `finger drawing is opt-in, and undo removes it`() {
        until { rule.onAllNodesWithTagCount("page") == 1 }
        val page = rule.onNodeWithTag("page")
        fun strokes() = runBlocking { app.dao.allStrokes().size }
        fun draw() = page.performTouchInput { swipe(Offset(200f, 200f), Offset(500f, 300f)) }
        draw(); rule.waitForIdle(); assertEquals(0, strokes())
        rule.onNodeWithContentDescription("Parmakla çiz").performClick()
        draw(); until { strokes() == 1 }
        rule.onNodeWithContentDescription("Çizimi geri al").performClick()
        until { strokes() == 0 }
        rule.onNodeWithContentDescription("Çizimi yinele").performClick()
        until { strokes() == 1 }
        rule.onNodeWithContentDescription("Silgi").performClick()
        page.performTouchInput { swipe(Offset(350f, 150f), Offset(350f, 350f)) }
        until { strokes() == 0 }
    }

    @Test fun `the pen draws without any setting, a palm beside it does not, and its side button erases`() {
        until { rule.onAllNodesWithTagCount("page") == 1 }
        val bounds = rule.onNodeWithTag("page").fetchSemanticsNode().boundsInWindow
        fun strokes() = runBlocking { app.dao.allStrokes() }
        fun send(action: Int, x: Float, y: Float, buttons: Int = 0, palm: Boolean = false) {
            val tools = if (palm) listOf(MotionEvent.TOOL_TYPE_STYLUS, MotionEvent.TOOL_TYPE_FINGER) else listOf(MotionEvent.TOOL_TYPE_STYLUS)
            val props = Array(tools.size) { i -> MotionEvent.PointerProperties().apply { id = i; toolType = tools[i] } }
            val coords = Array(tools.size) { i ->
                MotionEvent.PointerCoords().apply {
                    this.x = bounds.left + if (i == 0) x else 600f; this.y = bounds.top + if (i == 0) y else 600f
                    pressure = .7f; size = 1f
                }
            }
            val now = SystemClock.uptimeMillis()
            val event = MotionEvent.obtain(now, now, action, tools.size, props, coords, 0, buttons, 1f, 1f, 0, 0, InputDevice.SOURCE_STYLUS, 0)
            rule.runOnUiThread { rule.activity.window.decorView.dispatchTouchEvent(event) }
        }
        send(MotionEvent.ACTION_DOWN, 100f, 200f)
        send(MotionEvent.ACTION_MOVE, 200f, 220f)
        send(MotionEvent.ACTION_POINTER_DOWN or (1 shl MotionEvent.ACTION_POINTER_INDEX_SHIFT), 200f, 220f, palm = true)
        send(MotionEvent.ACTION_MOVE, 300f, 240f, palm = true)
        send(MotionEvent.ACTION_POINTER_UP or (1 shl MotionEvent.ACTION_POINTER_INDEX_SHIFT), 300f, 240f, palm = true)
        send(MotionEvent.ACTION_UP, 300f, 240f)
        until { strokes().size == 1 }
        val points = decodePoints(strokes().single().points)
        assertEquals(3, points.size)
        assertEquals(.7f, points[0].pressure, .01f)

        val button = MotionEvent.BUTTON_STYLUS_PRIMARY
        send(MotionEvent.ACTION_DOWN, 200f, 150f, button)
        send(MotionEvent.ACTION_MOVE, 200f, 220f, button)
        send(MotionEvent.ACTION_UP, 200f, 220f)
        until { strokes().isEmpty() }
    }

    @Test fun `a notebook page goes on down and sideways, and the journal only down`() {
        val book = Notebook(title = "Defter")
        val sheet = Page(notebookId = book.id, title = "Geniş")
        app.repository.save(book); app.repository.save(sheet)
        until { rule.onAllNodesWithTagCount("page") == 1 }
        val page = rule.onNodeWithTag("page")
        fun ends() = runBlocking { app.dao.allStrokes().map { decodePoints(it.points).last() } }
        rule.onNodeWithContentDescription("Parmakla çiz").performClick()
        // Two fingers scroll while one draws.
        fun drag(by: Offset) = page.performTouchInput {
            val at = visibleCentre()
            down(0, at - by / 2f); down(1, at - by / 2f + Offset(0f, 40f))
            repeat(10) { updatePointerBy(0, by / 10f); updatePointerBy(1, by / 10f); move() }
            up(0); up(1)
        }
        fun dot() = page.performTouchInput { down(visibleCentre()); up() }
        repeat(12) { drag(Offset(-200f, -200f)) }
        dot(); until { ends().size == 1 }
        assertTrue(ends()[0].x < 720 && ends()[0].y > 1000)

        rule.onNodeWithText("Notlar").performClick(); until { shown("Defter") }
        rule.onNodeWithText("Defter").performClick(); until { rule.onAllNodesWithTagCount("page") == 1 }
        repeat(12) { drag(Offset(-200f, -200f)) }
        dot(); until { ends().size == 2 }
        val far = ends().single { it.x > 720 }
        assertTrue("$far", far.x > 1000 && far.y > 1000)
        rule.onNodeWithContentDescription("Sayfanın başına dön").performClick()
        rule.waitForIdle(); dot(); until { ends().size == 3 }
        assertEquals(1, ends().count { it.x < 720 && it.y < 1000 })
    }

    @Test fun `the hand moves a notebook page every way with a finger or the pen, and draws nothing`() {
        val book = Notebook(title = "Defter")
        app.repository.save(book); app.repository.save(Page(notebookId = book.id, text = "Bir iki üç"))
        rule.onNodeWithText("Notlar").performClick(); until { shown("Defter") }
        rule.onNodeWithText("Defter").performClick(); until { rule.onAllNodesWithTagCount("page") == 1 }
        val page = rule.onNodeWithTag("page")
        fun at() = rule.runOnIdle { page.fetchSemanticsNode().config }.let {
            Offset(it[SemanticsProperties.HorizontalScrollAxisRange].value(), it[SemanticsProperties.VerticalScrollAxisRange].value())
        }
        val root = page.fetchSemanticsNode().boundsInWindow.topLeft
        fun drag(tool: Int, from: Offset, by: Offset) {
            val start = SystemClock.uptimeMillis()
            fun send(action: Int, step: Int) {
                val props = arrayOf(MotionEvent.PointerProperties().apply { id = 0; toolType = tool })
                val coords = arrayOf(MotionEvent.PointerCoords().apply { val p = root + from + by * (step / 10f); x = p.x; y = p.y; pressure = .5f; size = 1f })
                val event = MotionEvent.obtain(start, start + step * 16L, action, 1, props, coords, 0, 0, 1f, 1f, 0, 0, InputDevice.SOURCE_TOUCHSCREEN, 0)
                rule.runOnUiThread { rule.activity.window.decorView.dispatchTouchEvent(event) }
                rule.waitForIdle()
            }
            send(MotionEvent.ACTION_DOWN, 0)
            for (i in 1..10) send(MotionEvent.ACTION_MOVE, i)
            send(MotionEvent.ACTION_UP, 10)
        }
        // A finger moves it at once; where fingers draw, and with the pen, the hand does.
        for ((tool, hand) in listOf(MotionEvent.TOOL_TYPE_FINGER to false, MotionEvent.TOOL_TYPE_FINGER to true, MotionEvent.TOOL_TYPE_STYLUS to true)) {
            if (hand && tool == MotionEvent.TOOL_TYPE_FINGER) rule.onNodeWithContentDescription("Parmakla çiz").performClick()
            if (hand) rule.onNodeWithContentDescription("Sayfayı gezdir").performClick()
            val first = at()
            drag(tool, Offset(600f, 600f), Offset(-400f, -400f))
            val far = at()
            assertTrue("$first $far", far.x >= first.x + 380 && far.y >= first.y + 380)
            drag(tool, Offset(200f, 200f), Offset(300f, 300f))
            val back = at()
            assertTrue("$far $back", back.x <= far.x - 280 && back.y <= far.y - 280)
        }
        assertEquals(0, runBlocking { app.dao.allStrokes() }.size)
    }

    @Test fun `lists are made with buttons and go on while typing`() {
        until { rule.onAllNodesWithTagCount("page") == 1 }
        val text = rule.onNodeWithContentDescription("Sayfa metni")
        fun now() = runBlocking { app.repository.page("journal-${java.time.LocalDate.now().toEpochDay()}")?.text }
        fun press(label: String) = rule.onNodeWithContentDescription(label).performScrollTo().performClick()
        press("Çok düzeyli liste")
        text.performTextInput("Bir"); text.performTextInput("\n")
        press("Girintiyi artır")
        text.performTextInput("Alt")
        until { now() == "1.\u00A0Bir\n      1.1.\u00A0Alt" }
        press("Madde işaretleri")
        until { now() == "• Bir\n      ◦ Alt" }
        text.performTextInput("\n"); text.performTextInput("\n"); text.performTextInput("\n"); text.performTextInput("Son")
        until { now() == "• Bir\n      ◦ Alt\nSon" }
    }

    @Test fun `typing in the journal is kept across sections`() {
        until { rule.onAllNodesWithTagCount("page") == 1 }
        rule.onNodeWithContentDescription("Sayfa metni").performTextInput("Güzel bir gün")
        rule.onNodeWithText("Plan").performClick()
        rule.onAllNodesWithText("Bugün")[0].performClick()
        until { shown("Güzel bir gün") }
    }

    @Test fun `a branch becomes one linked task and one linked note`() {
        rule.onNodeWithText("Harita").performClick()
        until { shown("Yeni harita") }
        rule.onNodeWithText("Yeni harita").performClick()
        rule.onNodeWithText("Ad").performTextInput("Tatil")
        rule.onNodeWithText("Oluştur").performClick()
        until { rule.onAllNodesWithTagCount("map") == 1 }
        rule.onNodeWithTag("map").performTouchInput { click(center) }
        rule.onNodeWithText("Alt dal").performClick()
        rule.onNodeWithContentDescription("Dal adı").performTextInput("Bilet al")
        rule.onNodeWithContentDescription("Dal adı").performImeAction()
        rule.onNodeWithText("Görev yap").performClick()
        until { shown("Kaydet") }
        rule.onNodeWithText("Kaydet").performClick()
        until { shown("Göreve git") }
        // Undo steps past naming must not lose the link or make a second task.
        rule.onNodeWithContentDescription("Geri al").performClick()
        rule.onNodeWithContentDescription("Yinele").performClick()
        val branch = { runBlocking { app.dao.allNodes() }.firstOrNull { it.text == "Bilet al" } }
        until { branch()?.taskId != null }
        assertEquals("Bilet al", tasks().single().title)

        rule.onNodeWithTag("map").performTouchInput { click(center.copy(x = width * .67f)) }
        rule.waitForIdle()
        if (!shown("Not yap")) return fail("Dal seçilemedi")
        rule.onNodeWithText("Not yap").performClick()
        until { shown("Bilet al") && rule.onAllNodesWithTagCount("page") == 1 }
        assertNotNull(branch()!!.pageId)
        rule.onNodeWithContentDescription("Haritada göster").performClick()
        until { shown("Nota git") }
    }

    @Test fun `a branch suggests its own picture, which can be changed and undone`() {
        assertEquals("time", suggestedIcon("Süre uzatımı (md. 7/2)"))
        assertEquals("block", suggestedIcon("İptal")) // Turkish dotted I
        assertNull(suggestedIcon("Xyz (başvuru)"))
        rule.onNodeWithText("Harita").performClick()
        until { shown("Yeni harita") }
        val map = runBlocking { app.repository.addMaps("""<map><node TEXT="Kök"/></map>""".byteInputStream()); app.dao.allMaps().single() }
        until { shown("Kök") }
        rule.onNodeWithText("Kök").performClick()
        until { rule.onAllNodesWithTagCount("map") == 1 }
        rule.onNodeWithTag("map").performTouchInput { click(center) }
        fun icon() = runBlocking { app.repository.nodesOf(map.id).single { it.parentId == null }.icon }
        rule.onNodeWithContentDescription("Görsel seç").performClick()
        rule.onNodeWithContentDescription("Roket").performScrollTo().performClick()
        until { icon() == "rocket" }
        rule.onNodeWithContentDescription("Geri al").performClick()
        until { icon() == null }
    }

    @Test fun `an unnamed new branch is dropped`() {
        val map = app.repository.createMap("Boş")
        rule.onNodeWithText("Harita").performClick()
        until { shown("Boş") }
        rule.onNodeWithText("Boş").performClick()
        until { rule.onAllNodesWithTagCount("map") == 1 }
        rule.onNodeWithTag("map").performTouchInput { click(center) }
        rule.onNodeWithText("Alt dal").performClick()
        rule.onNodeWithContentDescription("Dal adı").performImeAction()
        rule.waitForIdle()
        assertEquals(1, runBlocking { app.repository.nodesOf(map.id) }.size)
    }

    @Test fun `a card dragged across the board changes status`() {
        app.repository.save(com.saruhan.ajanda.core.Task(title = "Rapor"))
        rule.onNodeWithText("Plan").performClick()
        rule.onNodeWithText("Pano").performClick()
        until { shown("Rapor") }
        rule.onNodeWithText("Rapor").performTouchInput {
            down(center); advanceEventTime(800); repeat(10) { moveBy(Offset(60f, 5f)); advanceEventTime(16) }; up()
        }
        until { tasks().single().status == Status.DOING }
    }

    private fun androidx.compose.ui.test.junit4.ComposeTestRule.onAllNodesWithTagCount(tag: String) =
        onAllNodes(androidx.compose.ui.test.hasTestTag(tag)).fetchSemanticsNodes().size

    @Test fun `the privacy notice opens from the settings`() {
        rule.onNodeWithContentDescription("Ayarlar").performClick()
        rule.onNodeWithText("Gizlilik metnini oku").performClick()
        until { rule.onAllNodesWithText("hiçbir kişisel veri toplamaz", substring = true).fetchSemanticsNodes().isNotEmpty() }
    }

    @Test fun `the language can be chosen and stays`() {
        rule.onNodeWithContentDescription("Ayarlar").performClick()
        rule.onNodeWithText("Türkçe").performClick()
        rule.onNodeWithText("English").performClick()
        rule.waitUntil(10_000) { rule.onAllNodesWithText("Language").fetchSemanticsNodes().isNotEmpty() }
        rule.onNodeWithText("Close").performClick()
        rule.onNodeWithText("Notes").performClick()
        rule.waitUntil(10_000) { rule.onAllNodesWithText("No notebooks yet").fetchSemanticsNodes().isNotEmpty() }
        assertEquals(com.saruhan.ajanda.core.Lang.ENGLISH, com.saruhan.ajanda.ui.Settings(rule.activity).language)
        assertEquals("en", rule.activity.resources.configuration.locales[0].language)
    }
}

/** Touches are given from the corner of what is in view. */
private fun androidx.compose.ui.test.TouchInjectionScope.visibleCentre() = Offset(visibleSize.width / 2f, visibleSize.height / 2f)
