package com.saruhan.ajanda.data

import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.saruhan.ajanda.core.*
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.cancel
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.runBlocking
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import java.io.ByteArrayOutputStream

@RunWith(AndroidJUnit4::class)
class RepositoryTest {
    private val scope = CoroutineScope(Dispatchers.Default)
    private val changes = mutableListOf<Pair<String, Task?>>()
    private lateinit var db: Db
    private lateinit var repo: Repository

    @Before fun open() {
        db = Room.inMemoryDatabaseBuilder(ApplicationProvider.getApplicationContext(), Db::class.java).build()
        repo = Repository(db.dao(), scope) { id, task -> changes += id to task }
    }

    @After fun close() { scope.cancel(); db.close() }

    private val page = Page.journal(20_000)
    private fun stroke(n: Long) =
        Stroke(id = "s$n", pageId = page.id, position = n, color = 1, width = 2f, points = encodePoints(listOf(InkPoint(1f, 2f))))

    @Test fun `text typed just before leaving is there on reopening`() = runBlocking {
        for (i in 1..200) repo.save(page.copy(text = "a".repeat(i)))
        assertEquals(200, repo.page(page.id)!!.text.length)
    }

    @Test fun `ink on an unsaved page keeps the page and does not erase its text`() = runBlocking {
        repo.changeInk(page, InkChange(added = listOf(stroke(1))))
        assertNotNull(repo.page(page.id))
        repo.save(page.copy(text = "not"))
        repo.changeInk(page, InkChange(added = listOf(stroke(2)), removed = listOf(stroke(1))))
        assertEquals("not", repo.page(page.id)!!.text)
        assertEquals(listOf("s2"), repo.strokesOf(page.id).map { it.id })
    }

    @Test fun `maps saved by the first version open in this one`() = runBlocking {
        val context = ApplicationProvider.getApplicationContext<android.app.Application>()
        val file = context.getDatabasePath("eski.db").apply { parentFile!!.mkdirs() }
        val schema = org.json.JSONObject(java.io.File("schemas/com.saruhan.ajanda.data.Db/1.json").readText()).getJSONObject("database")
        android.database.sqlite.SQLiteDatabase.openOrCreateDatabase(file, null).use { old ->
            val entities = schema.getJSONArray("entities")
            for (i in 0 until entities.length()) {
                val entity = entities.getJSONObject(i)
                fun run(sql: String) = old.execSQL(sql.replace("\${TABLE_NAME}", entity.getString("tableName")))
                run(entity.getString("createSql"))
                entity.optJSONArray("indices")?.let { for (j in 0 until it.length()) run(it.getJSONObject(j).getString("createSql")) }
            }
            val setup = schema.getJSONArray("setupQueries")
            for (i in 0 until setup.length()) old.execSQL(setup.getString(i))
            old.execSQL("INSERT INTO map_node (id, mapId, text, position, x, y, color, collapsed) VALUES ('n', 'm', 'Eski dal', 0, 5, 6, 2, 0)")
            old.version = 1
        }
        val now = Room.databaseBuilder(context, Db::class.java, "eski.db").build()
        val node = now.dao().allNodes().single()
        now.close()
        assertEquals("Eski dal", node.text); assertEquals(5f, node.x); assertNull(node.icon)
    }

    @Test fun `deleting linked task and notebook leaves working branches`() = runBlocking {
        val task = Task(title = "t"); val book = Notebook(title = "d"); val note = Page(notebookId = book.id)
        repo.save(task); repo.save(book); repo.save(note)
        val map = repo.createMap("Harita")
        val root = repo.nodesOf(map.id).single()
        repo.saveMap(map, listOf(root, MapNode(id = "a", mapId = map.id, parentId = root.id, text = "x", taskId = task.id, pageId = note.id)))
        repo.deleteTask(task.id); repo.deleteNotebook(book.id)
        val node = repo.nodesOf(map.id).first { it.id == "a" }
        assertNull(node.taskId); assertNull(node.pageId)
        assertNull(repo.page(note.id))
    }

    @Test fun `backup round trip restores everything and reschedules`() = runBlocking {
        val task = Task(title = "Şğüİöç")
        repo.save(task); repo.createMap("H"); repo.changeInk(page, InkChange(added = listOf(stroke(1))))
        val out = ByteArrayOutputStream(); repo.exportTo(out)
        val before = db.dao().snapshot()
        val extra = Task(title = "sonradan"); repo.save(extra); repo.deletePage(page.id)
        repo.importFrom(out.toByteArray().inputStream())
        assertEquals(before, db.dao().snapshot())
        assertEquals(null, changes.last { it.first == extra.id }.second)
        assertEquals(task, changes.last().second)
    }

    @Test fun `maps and folders move, and never into themselves`() = runBlocking {
        val outer = MapFolder(title = "Çalışma"); val inner = MapFolder(title = "BKÜ", parentId = outer.id)
        repo.save(outer); repo.save(inner)
        val map = repo.createMap("Harita", inner.id); val other = repo.createMap("Diğer", "yok")
        repo.moveFolder(outer.id, inner.id); repo.moveFolder(outer.id, outer.id)
        repo.moveMaps(listOf(other.id), outer.id)
        repo.renameFolder(inner.id, "BKÜ 2")
        assertEquals(outer.id, repo.map(other.id)!!.folderId)
        assertEquals(listOf("Çalışma" to 0, "BKÜ 2" to 1), repo.folders.first().tree().map { it.first.title to it.second })
        // Saving from an editor opened before the move does not take the map back.
        repo.saveMap(other, repo.nodesOf(other.id))
        repo.moveMaps(listOf(map.id), null)
        repo.saveMap(map, repo.nodesOf(map.id))
        assertEquals(outer.id, repo.map(other.id)!!.folderId); assertNull(repo.map(map.id)!!.folderId)
    }

    @Test fun `deleting a folder keeps what it held, one level up`() = runBlocking {
        val a = MapFolder(title = "a"); val b = MapFolder(title = "b", parentId = a.id); val c = MapFolder(title = "c", parentId = b.id)
        listOf(a, b, c).forEach(repo::save)
        val map = repo.createMap("Harita", b.id)
        repo.deleteFolder(b.id)
        assertEquals(a.id, repo.map(map.id)!!.folderId)
        assertEquals(mapOf("a" to null, "c" to a.id), repo.folders.first().associate { it.title to it.parentId })
        repo.deleteFolder(a.id)
        assertNull(repo.map(map.id)!!.folderId)
        assertEquals(1, repo.nodesOf(map.id).size)
    }

    @Test fun `a backup from before folders still restores, and one with a broken folder does not`() = runBlocking {
        val folder = MapFolder(title = "K"); repo.save(folder); repo.createMap("Harita", folder.id)
        val out = ByteArrayOutputStream(); repo.exportTo(out)
        val text = out.toString("UTF-8")
        val before = db.dao().snapshot()
        repo.importFrom(text.byteInputStream()); assertEquals(before, db.dao().snapshot())
        val loop = text.replace("\"title\":\"K\"", "\"title\":\"K\",\"parentId\":\"${folder.id}\"")
        assertNotEquals(text, loop)
        assertTrue(runCatching { repo.importFrom(loop.byteInputStream()) }.isFailure)
        val old = text.replace(Regex(",\"folders\":\\[.*]"), "").replace(",\"folderId\":\"${folder.id}\"", "")
        assertFalse(old.contains("folder"))
        repo.importFrom(old.byteInputStream())
        assertEquals(null, repo.maps.first().single().folderId); assertTrue(repo.folders.first().isEmpty())
    }

    @Test fun `important tasks come first, then earlier reminders`() = runBlocking {
        repo.save(Task(title = "3", createdAt = 1)); repo.save(Task(title = "4", createdAt = 2, priority = Priority.LOW))
        repo.save(Task(title = "2", createdAt = 3, reminderMinute = 60)); repo.save(Task(title = "1", createdAt = 4, priority = Priority.HIGH))
        repo.page("") // waits for the writes
        assertEquals(listOf("1", "2", "3", "4"), repo.tasks.first().map { it.title })
    }

    @Test fun `broken backup changes nothing`() = runBlocking {
        repo.save(Task(title = "kalsın"))
        val out = ByteArrayOutputStream(); repo.exportTo(out)
        val truncated = out.toByteArray().let { it.copyOf(it.size - 5) }
        for (bad in listOf(truncated, "merhaba".toByteArray(), ByteArray(0)))
            assertTrue(runCatching { repo.importFrom(bad.inputStream()) }.isFailure)
        assertEquals("kalsın", repo.tasks.first().single().title)
    }

    private fun mm(title: String) = """<map version="1.0.1"><node TEXT="$title">
        <node TEXT="Sağ &amp; üst" POSITION="right" FOLDED="true"><node TEXT="Alt"/></node>
        <node POSITION="left"><richcontent TYPE="NODE"><html><body><p>Zengin
          metin</p></body></html></richcontent><richcontent TYPE="NOTE"><html>gizli</html></richcontent></node>
        </node></map>"""

    @Test fun `map file is added next to existing maps`() = runBlocking {
        repo.createMap("Eski")
        assertEquals(1, repo.addMaps(mm("Yeni").byteInputStream()))
        assertEquals(setOf("Eski", "Yeni"), repo.maps.first().map { it.title }.toSet())
        val nodes = repo.nodesOf(repo.maps.first().first { it.title == "Yeni" }.id).associateBy { it.text }
        assertEquals(setOf("Yeni", "Sağ & üst", "Alt", "Zengin metin"), nodes.keys)
        assertTrue(nodes.getValue("Sağ & üst").collapsed)
        assertEquals(nodes.getValue("Sağ & üst").id, nodes.getValue("Alt").parentId)
        val placed = MapEditor(nodes.values.toList()) { NodeSize(100f, 30f) }.placed().associateBy { it.node.text }
        assertTrue(placed.getValue("Sağ & üst").left > 50 && placed.getValue("Zengin metin").right < -50)
    }

    @Test fun `zip adds its maps in order and a bad one adds nothing`() = runBlocking {
        fun zip(vararg files: Pair<String, String>) = ByteArrayOutputStream().also { out ->
            java.util.zip.ZipOutputStream(out).use { z ->
                files.forEach { (name, text) -> z.putNextEntry(java.util.zip.ZipEntry(name)); z.write(text.toByteArray()) }
            }
        }.toByteArray().inputStream()
        for (bad in listOf(zip("1.mm" to mm("A"), "2.mm" to "<map><node"), zip("a.txt" to "x"), "{}".byteInputStream(), "".byteInputStream())) {
            assertTrue(runCatching { repo.addMaps(bad) }.isFailure)
        }
        assertEquals(emptyList<MindMap>(), repo.maps.first())
        assertEquals(2, repo.addMaps(zip("2.mm" to mm("B"), "not.txt" to "x", "1.mm" to mm("A"))))
        assertEquals(listOf("A", "B"), repo.maps.first().map { it.title })
    }
}
