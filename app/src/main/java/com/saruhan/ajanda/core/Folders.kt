package com.saruhan.ajanda.core

import androidx.room.Entity
import androidx.room.PrimaryKey
import kotlinx.serialization.Serializable

/** A folder of mind maps, inside another one or, without [parentId], at the top. */
@Serializable
@Entity(tableName = "map_folder")
data class MapFolder(
    @PrimaryKey val id: String = newId(),
    val title: String,
    val parentId: String? = null,
    val color: Int = 0,
)

fun List<MapFolder>.inside(parent: String?) = filter { it.parentId == parent }

/** Every folder below its parent with its depth, leaving out [without] and all it holds. */
fun List<MapFolder>.tree(without: String? = null): List<Pair<MapFolder, Int>> {
    fun below(parent: String?, depth: Int): List<Pair<MapFolder, Int>> =
        inside(parent).filter { it.id != without }.flatMap { listOf(it to depth) + below(it.id, depth + 1) }
    return below(null, 0)
}

/** Whether [id] is [ancestor] or somewhere inside it. */
fun List<MapFolder>.isWithin(id: String?, ancestor: String): Boolean {
    val parents = associate { it.id to it.parentId }
    return generateSequence(id) { parents[it] }.take(size + 1).any { it == ancestor }
}
