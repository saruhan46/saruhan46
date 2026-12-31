package com.saruhan.ajanda.web

import android.app.Application
import android.os.Looper
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.saruhan.ajanda.AjandaApp
import com.saruhan.ajanda.core.*
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.runBlocking
import kotlinx.serialization.json.*
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Shadows.shadowOf
import java.net.Socket

/** Talks to the web link over a real connection, as a browser does. */
@RunWith(AndroidJUnit4::class)
class WebTest {
    private val app get() = ApplicationProvider.getApplicationContext<Application>() as AjandaApp
    private var cookie = ""

    @Before fun start() = app.web.start()
    @After fun stop() = app.web.stop()

    /** Runs [work] elsewhere while this, the main thread, keeps serving edits. */
    private fun <T> away(work: suspend () -> T): T {
        val job = CoroutineScope(Dispatchers.IO).async { runCatching { work() } }
        val end = System.currentTimeMillis() + 15_000
        while (!job.isCompleted) {
            check(System.currentTimeMillis() < end) { "No answer" }
            shadowOf(Looper.getMainLooper()).idle(); Thread.sleep(2)
        }
        return runBlocking { job.await().getOrThrow() }
    }

    private class Answer(val status: Int, val head: String, val body: String) { val json get() = Json.parseToJsonElement(body).jsonObject }

    private fun call(path: String, body: String? = null, type: String = "application/json") = away {
        Socket("127.0.0.1", app.web.port!!).use { socket ->
            val bytes = body?.toByteArray()
            val head = "${if (body == null) "GET" else "POST"} $path HTTP/1.1\r\nHost: x\r\nCookie: $cookie\r\n" +
                (if (bytes == null) "" else "Content-Type: $type\r\nContent-Length: ${bytes.size}\r\n") + "\r\n"
            socket.getOutputStream().apply { write(head.toByteArray() + (bytes ?: ByteArray(0))); flush() }
            val text = socket.getInputStream().readBytes().decodeToString()
            Answer(text.substringAfter(' ').substringBefore(' ').toInt(), text.substringBefore("\r\n\r\n"), text.substringAfter("\r\n\r\n"))
        }
    }

    private fun enter() {
        val answer = call("/api/login", """{"code":"${app.web.code}"}""")
        assertEquals(200, answer.status)
        cookie = answer.head.lines().first { it.startsWith("Set-Cookie") }.substringAfter(": ").substringBefore(';')
    }

    @Test fun `nothing is shown or changed without the code, which works once`() {
        app.repository.save(Task(title = "Gizli"))
        for (path in listOf("tasks", "maps", "notes", "events", "backup", "map/x", "page/journal-1")) assertEquals(path, 401, call("/api/$path").status)
        assertEquals(401, call("/api/task", """{"title":"x"}""").status)
        val code = app.web.code
        val wrong = if (code == "000000") "111111" else "000000"
        assertEquals(403, call("/api/login", """{"code":"$wrong"}""").status)
        enter()
        assertTrue(call("/api/tasks").body.contains("Gizli"))
        cookie = ""
        assertEquals(403, call("/api/login", """{"code":"$code"}""").status)
        // A page's own files are not a way to others.
        assertEquals(200, call("/").status)
        assertEquals(401, call("/../web/app.js").status)
    }

    @Test fun `a browser is let in again after a restart, until it is forgotten`() {
        enter()
        app.web.stop(); app.web.start()
        assertEquals(200, call("/api/tasks").status)
        app.web.forgetAll()
        assertEquals(401, call("/api/tasks").status)
    }

    @Test fun `other sites and damaged data are turned away`() {
        enter()
        assertEquals(415, call("/api/task", """{"title":"x"}""", "text/plain").status)
        for (bad in listOf("""{"title":" "}""", """{"title":"x","day":99999999999}""", """{"title":"x","reminderMinute":60}""", "{", "[]")) {
            assertEquals(bad, 400, call("/api/task", bad).status)
        }
        assertEquals(400, call("/api/page/edit", """{"id":"journal-5","op":"draw","points":"AAAA"}""").status)
        assertEquals(400, call("/api/map/import", "harita değil", "application/octet-stream").status)
        assertEquals(404, call("/api/page/edit", """{"id":"yok","op":"text","text":"x"}""").status)
        assertTrue(runBlocking { app.dao.allTasks() + app.dao.allPages() + app.dao.allMaps() }.isEmpty())
    }

    @Test fun `the web and an open screen edit the same map and page`() {
        enter()
        val id = call("/api/map/new", """{"title":"Konu"}""").json["id"]!!.jsonPrimitive.content
        val open = away { kotlinx.coroutines.withContext(Dispatchers.Main) { app.editors.maps.open(id)!! } }
        val root = open.editor.root.id
        open.change { open.editor.addChild(root, "Tabletten") }
        val view = call("/api/map/edit", """{"id":"$id","op":"child","node":"$root","text":"Webden"}""")
        assertEquals(200, view.status)
        assertEquals(setOf("Konu", "Tabletten", "Webden"), open.placed.map { it.node.text }.toSet())
        assertEquals(3, runBlocking { app.repository.nodesOf(id) }.size)
        open.change(open.editor::undo)
        assertEquals(2, call("/api/map/$id").json["nodes"]!!.jsonArray.size)
        assertEquals(409, call("/api/map/edit", """{"id":"$id","op":"delete","node":"yok"}""").status)

        val page = away { kotlinx.coroutines.withContext(Dispatchers.Main) { app.editors.pages.open("journal-20000")!! } }
        page.update { it.copy(title = "Tabletten") }
        assertEquals(200, call("/api/page/edit", """{"id":"journal-20000","op":"text","text":"Webden"}""").status)
        assertEquals("Webden", page.page.text)
        val points = encodePoints(listOf(InkPoint(1f, 2f), InkPoint(5f, 6f)))
        call("/api/page/edit", """{"id":"journal-20000","op":"draw","points":"$points"}""")
        assertEquals(1, page.strokes.size)
        val far = encodePoints(listOf(InkPoint(50_000f, 90_000f)))
        assertEquals(200, call("/api/page/edit", """{"id":"journal-20000","op":"draw","points":"$far"}""").status)
        page.undo()
        val stored = runBlocking { app.repository.page("journal-20000")!! }
        assertEquals("Tabletten" to "Webden", stored.title to stored.text)
        assertEquals(1, runBlocking { app.repository.strokesOf("journal-20000") }.size)
    }

    @Test fun `a branch abandoned on the tablet does not take the web's edit with it`() {
        val map = app.repository.createMap("Konu")
        val open = away { kotlinx.coroutines.withContext(Dispatchers.Main) { app.editors.maps.open(map.id)!! } }
        val draft = open.editor.addChild(open.editor.root.id)
        open.change { open.editor.addChild(open.editor.root.id, "Webden") }
        open.editor.abandon(draft)
        assertEquals(listOf("Konu", "Webden"), open.editor.nodes.map { it.text })
    }

    @Test fun `folders are made, filled and emptied, also under an open map`() {
        enter()
        fun id(answer: Answer) = answer.json["id"]!!.jsonPrimitive.content
        val folder = id(call("/api/folder/new", """{"title":"BKÜ"}"""))
        val inner = id(call("/api/folder/new", """{"title":"İzinler","to":"$folder"}"""))
        val map = id(call("/api/map/new", """{"title":"Konu","to":"$inner"}"""))
        fun place() = call("/api/maps").json["maps"]!!.jsonArray.single().jsonObject["folder"]!!.jsonPrimitive.contentOrNull
        assertEquals(inner, place())
        val root = call("/api/map/$map").json["nodes"]!!.jsonArray[0].jsonObject["id"]!!.jsonPrimitive.content
        assertEquals(200, call("/api/map/move", """{"ids":["$map"],"to":"$folder"}""").status)
        assertEquals(200, call("/api/map/edit", """{"id":"$map","op":"child","node":"$root","text":"Dal"}""").status)
        assertEquals(folder, place())
        call("/api/folder/move", """{"ids":["$folder"],"to":"$inner"}""")
        assertEquals(400, call("/api/folder/new", """{"title":" "}""").status)
        assertEquals(400, call("/api/folder/move", """{"ids":[]}""").status)
        call("/api/folder/rename", """{"id":"$inner","title":"Yeni"}""")
        call("/api/folder/delete", """{"id":"$folder"}""")
        assertNull(place())
        val left = call("/api/maps").json["folders"]!!.jsonArray.single().jsonObject
        assertEquals("Yeni", left["title"]!!.jsonPrimitive.content)
    }

    @Test fun `a deleted page does not come back`() {
        enter()
        val page = call("/api/notebook/new", """{"title":"Defter"}""").json["id"]!!.jsonPrimitive.content
        assertEquals(200, call("/api/page/edit", """{"id":"$page","op":"text","text":"x"}""").status)
        app.repository.deletePage(page)
        assertEquals(404, call("/api/page/edit", """{"id":"$page","op":"text","text":"y"}""").status)
        assertTrue(runBlocking { app.dao.allPages() }.isEmpty())
    }

    @Test fun `the page speaks the language of the app`() {
        assertEquals("tr", call("/lang.json").json["code"]!!.jsonPrimitive.content)
        app.settings.language = Lang.ARABIC
        val speech = call("/lang.json").json
        assertEquals("ar", speech["code"]!!.jsonPrimitive.content)
        assertTrue(speech["rtl"]!!.jsonPrimitive.boolean)
        assertEquals("حذف", speech["texts"]!!.jsonObject["Sil"]!!.jsonPrimitive.content)
        assertTrue(call("/icons.json").body.contains("صاروخ"))
    }
}
