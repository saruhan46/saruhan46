package com.saruhan.ajanda.web

import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.ArrowBack
import androidx.compose.material.icons.automirrored.rounded.DriveFileMove
import androidx.compose.material.icons.automirrored.rounded.FormatListBulleted
import androidx.compose.material.icons.automirrored.rounded.FormatIndentDecrease
import androidx.compose.material.icons.automirrored.rounded.FormatIndentIncrease
import androidx.compose.material.icons.automirrored.rounded.KeyboardArrowLeft
import androidx.compose.material.icons.automirrored.rounded.KeyboardArrowRight
import androidx.compose.material.icons.automirrored.rounded.Logout
import androidx.compose.material.icons.automirrored.rounded.MenuBook
import androidx.compose.material.icons.automirrored.rounded.NoteAdd
import androidx.compose.material.icons.automirrored.rounded.Notes
import androidx.compose.material.icons.automirrored.rounded.Redo
import androidx.compose.material.icons.automirrored.rounded.Undo
import androidx.compose.material.icons.rounded.AccountTree
import androidx.compose.material.icons.rounded.Add
import androidx.compose.material.icons.rounded.AddTask
import androidx.compose.material.icons.rounded.AutoAwesome
import androidx.compose.material.icons.rounded.BorderColor
import androidx.compose.material.icons.rounded.CalendarMonth
import androidx.compose.material.icons.rounded.CenterFocusStrong
import androidx.compose.material.icons.rounded.Check
import androidx.compose.material.icons.rounded.CheckBox
import androidx.compose.material.icons.rounded.CheckBoxOutlineBlank
import androidx.compose.material.icons.rounded.DarkMode
import androidx.compose.material.icons.rounded.Delete
import androidx.compose.material.icons.rounded.Download
import androidx.compose.material.icons.rounded.Edit
import androidx.compose.material.icons.rounded.Flag
import androidx.compose.material.icons.rounded.Folder
import androidx.compose.material.icons.rounded.FormatListNumbered
import androidx.compose.material.icons.rounded.GridOn
import androidx.compose.material.icons.rounded.Hub
import androidx.compose.material.icons.rounded.LightMode
import androidx.compose.material.icons.rounded.NotificationsNone
import androidx.compose.material.icons.rounded.SubdirectoryArrowRight
import androidx.compose.material.icons.rounded.UnfoldLess
import androidx.compose.material.icons.rounded.UnfoldMore
import androidx.compose.material.icons.rounded.VerticalAlignBottom
import androidx.compose.material.icons.rounded.WbSunny
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.graphics.vector.PathNode
import androidx.compose.ui.graphics.vector.VectorGroup
import androidx.compose.ui.graphics.vector.VectorPath
import com.saruhan.ajanda.ui.MapIcons
import kotlinx.serialization.json.add
import kotlinx.serialization.json.addJsonObject
import kotlinx.serialization.json.buildJsonArray
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.put
import kotlinx.serialization.json.putJsonArray
import kotlinx.serialization.json.putJsonObject

/** The app's own icons as SVG paths, so the web pages show the same ones. */
internal fun webIcons(): String = buildJsonObject {
    putJsonObject("ui") {
        mapOf(
            "today" to Icons.Rounded.WbSunny, "map" to Icons.Rounded.Hub, "plan" to Icons.Rounded.CalendarMonth,
            "notes" to Icons.AutoMirrored.Rounded.MenuBook, "back" to Icons.AutoMirrored.Rounded.ArrowBack,
            "left" to Icons.AutoMirrored.Rounded.KeyboardArrowLeft, "right" to Icons.AutoMirrored.Rounded.KeyboardArrowRight,
            "logout" to Icons.AutoMirrored.Rounded.Logout, "undo" to Icons.AutoMirrored.Rounded.Undo, "redo" to Icons.AutoMirrored.Rounded.Redo,
            "note" to Icons.AutoMirrored.Rounded.Notes, "addnote" to Icons.AutoMirrored.Rounded.NoteAdd, "tidy" to Icons.Rounded.AccountTree,
            "add" to Icons.Rounded.Add, "addtask" to Icons.Rounded.AddTask, "picture" to Icons.Rounded.AutoAwesome,
            "marker" to Icons.Rounded.BorderColor, "fit" to Icons.Rounded.CenterFocusStrong, "check" to Icons.Rounded.Check,
            "done" to Icons.Rounded.CheckBox, "open" to Icons.Rounded.CheckBoxOutlineBlank, "dark" to Icons.Rounded.DarkMode,
            "light" to Icons.Rounded.LightMode, "delete" to Icons.Rounded.Delete, "download" to Icons.Rounded.Download,
            "edit" to Icons.Rounded.Edit, "folder" to Icons.Rounded.Folder, "move" to Icons.AutoMirrored.Rounded.DriveFileMove, "flag" to Icons.Rounded.Flag, "paper" to Icons.Rounded.GridOn,
            "bell" to Icons.Rounded.NotificationsNone, "child" to Icons.Rounded.SubdirectoryArrowRight,
            "sibling" to Icons.Rounded.VerticalAlignBottom, "fold" to Icons.Rounded.UnfoldLess, "unfold" to Icons.Rounded.UnfoldMore,
            "bullets" to Icons.AutoMirrored.Rounded.FormatListBulleted, "numbers" to Icons.Rounded.FormatListNumbered,
            "outdent" to Icons.AutoMirrored.Rounded.FormatIndentDecrease, "indent" to Icons.AutoMirrored.Rounded.FormatIndentIncrease,
        ).forEach { (name, icon) -> put(name, svg(icon)) }
    }
    putJsonArray("map") {
        MapIcons.forEach { addJsonObject { put("key", it.key); put("label", it.label); put("path", svg(it.image)) } }
    }
}.toString()

private fun svg(image: ImageVector) = buildString {
    fun add(group: VectorGroup) {
        for (part in group) when (part) {
            is VectorGroup -> add(part)
            is VectorPath -> part.pathData.forEach { append(svg(it)) }
        }
    }
    add(image.root)
}

private fun svg(node: PathNode): String {
    fun flag(value: Boolean) = if (value) 1 else 0
    return when (node) {
        is PathNode.Close -> "Z"
        is PathNode.MoveTo -> "M${node.x} ${node.y}"
        is PathNode.RelativeMoveTo -> "m${node.dx} ${node.dy}"
        is PathNode.LineTo -> "L${node.x} ${node.y}"
        is PathNode.RelativeLineTo -> "l${node.dx} ${node.dy}"
        is PathNode.HorizontalTo -> "H${node.x}"
        is PathNode.RelativeHorizontalTo -> "h${node.dx}"
        is PathNode.VerticalTo -> "V${node.y}"
        is PathNode.RelativeVerticalTo -> "v${node.dy}"
        is PathNode.CurveTo -> "C${node.x1} ${node.y1} ${node.x2} ${node.y2} ${node.x3} ${node.y3}"
        is PathNode.RelativeCurveTo -> "c${node.dx1} ${node.dy1} ${node.dx2} ${node.dy2} ${node.dx3} ${node.dy3}"
        is PathNode.ReflectiveCurveTo -> "S${node.x1} ${node.y1} ${node.x2} ${node.y2}"
        is PathNode.RelativeReflectiveCurveTo -> "s${node.dx1} ${node.dy1} ${node.dx2} ${node.dy2}"
        is PathNode.QuadTo -> "Q${node.x1} ${node.y1} ${node.x2} ${node.y2}"
        is PathNode.RelativeQuadTo -> "q${node.dx1} ${node.dy1} ${node.dx2} ${node.dy2}"
        is PathNode.ReflectiveQuadTo -> "T${node.x} ${node.y}"
        is PathNode.RelativeReflectiveQuadTo -> "t${node.dx} ${node.dy}"
        is PathNode.ArcTo -> with(node) {
            "A$horizontalEllipseRadius $verticalEllipseRadius $theta ${flag(isMoreThanHalf)} ${flag(isPositiveArc)} $arcStartX $arcStartY"
        }
        is PathNode.RelativeArcTo -> with(node) {
            "a$horizontalEllipseRadius $verticalEllipseRadius $theta ${flag(isMoreThanHalf)} ${flag(isPositiveArc)} $arcStartDx $arcStartDy"
        }
    }
}
