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
}
