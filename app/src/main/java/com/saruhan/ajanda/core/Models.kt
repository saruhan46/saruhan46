package com.saruhan.ajanda.core

import androidx.room.ColumnInfo
import androidx.room.Entity
import androidx.room.Index
import androidx.room.PrimaryKey
import kotlinx.serialization.Serializable
import java.util.UUID

fun newId(): String = UUID.randomUUID().toString()

enum class Status(private val text: String) { TODO("Yapılacak"), DOING("Yapılıyor"), DONE("Bitti"); val label get() = t(text) }

enum class Priority(private val text: String) { LOW("Düşük"), NORMAL("Normal"), HIGH("Yüksek"); val label get() = t(text) }

enum class Paper(private val text: String) { LINED("Çizgili"), GRID("Kareli"), DOTTED("Noktalı"), BLANK("Düz"); val label get() = t(text) }

@Serializable
@Entity(tableName = "task")
data class Task(
    @PrimaryKey val id: String = newId(),
    val title: String,
    val notes: String = "",
    /** Epoch day; null when the task has no date. */
    val day: Long? = null,
    /** Minute of [day] at which to notify; null for no reminder. */
    val reminderMinute: Int? = null,
    val priority: Priority = Priority.NORMAL,
    val status: Status = Status.TODO,
    val createdAt: Long = System.currentTimeMillis(),
)

@Serializable
@Entity(tableName = "mind_map")
data class MindMap(
    @PrimaryKey val id: String = newId(),
    val title: String,
    val updatedAt: Long = System.currentTimeMillis(),
    /** Changed only by moving the map; saving its contents leaves it be. */
    val folderId: String? = null,
)

/** [x] and [y] are the offset of this node's centre from its parent's centre (absolute for the root). */
@Serializable
@Entity(tableName = "map_node", indices = [Index("mapId")])
data class MapNode(
    @PrimaryKey val id: String = newId(),
    val mapId: String,
    val parentId: String?,
    val text: String,
    val x: Float = 0f,
    val y: Float = 0f,
    val color: Int = 0,
    val collapsed: Boolean = false,
    val position: Int = 0,
    val taskId: String? = null,
    val pageId: String? = null,
    /** A picture's key, empty for none, or null to suit the text. */
    val icon: String? = null,
)

@Serializable
@Entity(tableName = "notebook")
data class Notebook(
    @PrimaryKey val id: String = newId(),
    val title: String,
    val color: Int = 0,
    val createdAt: Long = System.currentTimeMillis(),
)

/** A page of a notebook, or a day's journal page when [notebookId] is null. */
@Serializable
@Entity(tableName = "page", indices = [Index("notebookId")])
data class Page(
    @PrimaryKey val id: String = newId(),
    val notebookId: String?,
    val title: String = "",
    val text: String = "",
    val paper: Paper = Paper.LINED,
    val createdAt: Long = System.currentTimeMillis(),
) {
    companion object {
        fun journal(day: Long) = Page(id = "journal-$day", notebookId = null)
    }
}

/** One pen stroke. Stored one per row so that a full page never exceeds SQLite's row window. */
@Serializable
@Entity(tableName = "stroke", indices = [Index("pageId")])
data class Stroke(
    @PrimaryKey val id: String = newId(),
    val pageId: String,
    val position: Long,
    val color: Int,
    val width: Float,
    val highlighter: Boolean = false,
    @ColumnInfo(typeAffinity = ColumnInfo.TEXT) val points: String,
)
