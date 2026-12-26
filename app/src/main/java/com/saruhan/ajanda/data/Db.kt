package com.saruhan.ajanda.data

import androidx.room.AutoMigration
import androidx.room.Dao
import androidx.room.Database
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import androidx.room.RoomDatabase
import androidx.room.Transaction
import androidx.room.Upsert
import com.saruhan.ajanda.core.MapNode
import com.saruhan.ajanda.core.MindMap
import com.saruhan.ajanda.core.Notebook
import com.saruhan.ajanda.core.Page
import com.saruhan.ajanda.core.Stroke
import com.saruhan.ajanda.core.Task
import kotlinx.coroutines.flow.Flow

@Database(
    entities = [Task::class, MindMap::class, MapNode::class, Notebook::class, Page::class, Stroke::class],
    version = 2,
    autoMigrations = [AutoMigration(1, 2)],
)
abstract class Db : RoomDatabase() {
    abstract fun dao(): AjandaDao
}

@Dao
interface AjandaDao {
    @Query("SELECT * FROM task ORDER BY createdAt")
    fun tasks(): Flow<List<Task>>

    @Query("SELECT * FROM task") suspend fun allTasks(): List<Task>
    @Query("SELECT * FROM task WHERE id = :id") suspend fun task(id: String): Task?
    @Upsert suspend fun putTask(task: Task)
    @Query("DELETE FROM task WHERE id = :id") suspend fun removeTask(id: String)
    @Query("UPDATE map_node SET taskId = NULL WHERE taskId = :id") suspend fun unlinkTask(id: String)

    @Transaction
    suspend fun deleteTask(id: String) {
        removeTask(id)
        unlinkTask(id)
    }

    @Query("SELECT * FROM mind_map ORDER BY updatedAt DESC") fun maps(): Flow<List<MindMap>>
    @Query("SELECT * FROM mind_map") suspend fun allMaps(): List<MindMap>
    @Query("SELECT * FROM mind_map WHERE id = :id") suspend fun map(id: String): MindMap?
    @Upsert suspend fun putMap(map: MindMap)
    @Query("DELETE FROM mind_map WHERE id = :id") suspend fun removeMap(id: String)
    @Query("SELECT * FROM map_node") fun nodes(): Flow<List<MapNode>>
    @Query("SELECT * FROM map_node") suspend fun allNodes(): List<MapNode>
    @Query("SELECT * FROM map_node WHERE mapId = :mapId") suspend fun nodesOf(mapId: String): List<MapNode>
    @Upsert suspend fun putNodes(nodes: List<MapNode>)
    @Query("DELETE FROM map_node WHERE mapId = :mapId") suspend fun removeNodes(mapId: String)

    @Transaction
    suspend fun saveMap(map: MindMap, nodes: List<MapNode>) {
        putMap(map)
        removeNodes(map.id)
        putNodes(nodes)
    }

    @Transaction
    suspend fun addMaps(maps: List<Pair<MindMap, List<MapNode>>>) = maps.forEach { (map, nodes) -> saveMap(map, nodes) }

    @Transaction
    suspend fun deleteMap(id: String) {
        removeNodes(id)
        removeMap(id)
    }

    @Query("SELECT * FROM notebook ORDER BY createdAt") fun notebooks(): Flow<List<Notebook>>
    @Query("SELECT * FROM notebook") suspend fun allNotebooks(): List<Notebook>
    @Upsert suspend fun putNotebook(notebook: Notebook)
    @Query("DELETE FROM notebook WHERE id = :id") suspend fun removeNotebook(id: String)

    @Query("SELECT * FROM page WHERE notebookId IS NOT NULL ORDER BY createdAt") fun pages(): Flow<List<Page>>
    @Query("SELECT * FROM page") suspend fun allPages(): List<Page>
    @Query("SELECT * FROM page WHERE id = :id") suspend fun page(id: String): Page?
    @Query("SELECT id FROM page WHERE notebookId = :id") suspend fun pageIds(id: String): List<String>
    @Upsert suspend fun putPage(page: Page)
    @Insert(onConflict = OnConflictStrategy.IGNORE) suspend fun addPageIfMissing(page: Page)
    @Query("DELETE FROM page WHERE id = :id") suspend fun removePage(id: String)
    @Query("DELETE FROM stroke WHERE pageId = :id") suspend fun removeStrokesOf(id: String)
    @Query("UPDATE map_node SET pageId = NULL WHERE pageId = :id") suspend fun unlinkPage(id: String)

    @Transaction
    suspend fun deletePage(id: String) {
        removePage(id)
        removeStrokesOf(id)
        unlinkPage(id)
    }

    @Transaction
    suspend fun deleteNotebook(id: String) {
        pageIds(id).forEach { deletePage(it) }
        removeNotebook(id)
    }

    @Query("SELECT * FROM stroke WHERE pageId = :pageId ORDER BY position") suspend fun strokesOf(pageId: String): List<Stroke>
    @Query("SELECT * FROM stroke") suspend fun allStrokes(): List<Stroke>
    @Upsert suspend fun putStrokes(strokes: List<Stroke>)
    @Query("DELETE FROM stroke WHERE id = :id") suspend fun removeStroke(id: String)

    @Transaction
    suspend fun changeInk(page: Page, added: List<Stroke>, removed: List<Stroke>) {
        addPageIfMissing(page)
        removed.forEach { removeStroke(it.id) }
        putStrokes(added)
    }

    @Query("DELETE FROM task") suspend fun clearTasks()
    @Query("DELETE FROM mind_map") suspend fun clearMaps()
    @Query("DELETE FROM map_node") suspend fun clearNodes()
    @Query("DELETE FROM notebook") suspend fun clearNotebooks()
    @Query("DELETE FROM page") suspend fun clearPages()
    @Query("DELETE FROM stroke") suspend fun clearStrokes()

    @Transaction
    suspend fun snapshot() =
        Backup(1, allTasks(), allMaps(), allNodes(), allNotebooks(), allPages(), allStrokes())

    @Transaction
    suspend fun replaceAll(backup: Backup) {
        clearTasks(); clearMaps(); clearNodes(); clearNotebooks(); clearPages(); clearStrokes()
        backup.tasks.forEach { putTask(it) }
        backup.maps.forEach { putMap(it) }
        putNodes(backup.nodes)
        backup.notebooks.forEach { putNotebook(it) }
        backup.pages.forEach { putPage(it) }
        putStrokes(backup.strokes)
    }
}
