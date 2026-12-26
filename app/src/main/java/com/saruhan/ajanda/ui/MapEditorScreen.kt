package com.saruhan.ajanda.ui

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.gestures.calculateCentroid
import androidx.compose.foundation.gestures.calculatePan
import androidx.compose.foundation.gestures.calculateZoom
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.ArrowBack
import androidx.compose.material.icons.automirrored.rounded.NoteAdd
import androidx.compose.material.icons.automirrored.rounded.Notes
import androidx.compose.material.icons.automirrored.rounded.Redo
import androidx.compose.material.icons.automirrored.rounded.Undo
import androidx.compose.material.icons.rounded.AccountTree
import androidx.compose.material.icons.rounded.AddTask
import androidx.compose.material.icons.rounded.CenterFocusStrong
import androidx.compose.material.icons.rounded.CheckBox
import androidx.compose.material.icons.rounded.CheckBoxOutlineBlank
import androidx.compose.material.icons.rounded.Delete
import androidx.compose.material.icons.rounded.Edit
import androidx.compose.material.icons.rounded.SubdirectoryArrowRight
import androidx.compose.material.icons.rounded.UnfoldLess
import androidx.compose.material.icons.rounded.UnfoldMore
import androidx.compose.material.icons.rounded.VerticalAlignBottom
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.VerticalDivider
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.Stable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ColorFilter
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.compositeOver
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.translate
import androidx.compose.ui.graphics.drawscope.withTransform
import androidx.compose.ui.graphics.vector.VectorPainter
import androidx.compose.ui.graphics.vector.rememberVectorPainter
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.input.pointer.positionChanged
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalFontFamilyResolver
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextLayoutResult
import androidx.compose.ui.text.TextMeasurer
import androidx.compose.ui.text.TextRange
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.saruhan.ajanda.core.MapEditor
import com.saruhan.ajanda.core.MapNode
import com.saruhan.ajanda.core.MindMap
import com.saruhan.ajanda.core.NodeSize
import com.saruhan.ajanda.core.Notebook
import com.saruhan.ajanda.core.Page
import com.saruhan.ajanda.core.PlacedNode
import com.saruhan.ajanda.core.Status
import com.saruhan.ajanda.core.Task
import com.saruhan.ajanda.data.Repository

private const val PAD_X = 18f
private const val PAD_Y = 11f
private const val BADGE = 24f
private const val HANDLE = 11f

fun link(from: Offset, to: Offset) = Path().apply {
    moveTo(from.x, from.y)
    val bend = (to.x - from.x) * .5f
    cubicTo(from.x + bend, from.y, to.x - bend, to.y, to.x, to.y)
}

fun stroke(width: Float) = Stroke(width, cap = StrokeCap.Round)

/** Measures node text in map units (1 unit = 1 dp at zoom 1) and remembers the result. */
private class NodeText(private val measurer: TextMeasurer) {
    private val cache = HashMap<Pair<Boolean, String>, TextLayoutResult>()

    fun layout(node: MapNode): TextLayoutResult {
        val root = node.parentId == null
        return cache.getOrPut(root to node.text) {
            measurer.measure(
                node.text.ifEmpty { "…" }, if (root) RootStyle else NodeStyle,
                constraints = Constraints(maxWidth = if (root) 320 else 250),
            )
        }
    }

    fun size(node: MapNode): NodeSize {
        val text = layout(node).size
        val badges = listOf(node.taskId, node.pageId).count { it != null }
        val extra = if (node.parentId == null) 8f else 0f
        return NodeSize(maxOf(text.width.toFloat(), 24f) + badges * BADGE + (PAD_X + extra) * 2, text.height + (PAD_Y + extra) * 2)
    }

    companion object {
        val NodeStyle = TextStyle(fontSize = 16.sp, lineHeight = 21.sp)
        val RootStyle = TextStyle(fontSize = 22.sp, lineHeight = 27.sp, fontFamily = Display, fontWeight = FontWeight.Bold)
    }
}

/** Map position and zoom on screen: screen = world * zoom + pan. */
@Stable
private class Viewport {
    var zoom by mutableFloatStateOf(1f)
    var pan by mutableStateOf(Offset.Zero)
    var size = IntSize.Zero

    fun toWorld(screen: Offset) = (screen - pan) / zoom
    fun toScreen(x: Float, y: Float) = Offset(x, y) * zoom + pan

    fun zoomBy(factor: Float, around: Offset, unit: Float) {
        val next = (zoom * factor).coerceIn(.2f * unit, 3f * unit)
        pan = around - (around - pan) * (next / zoom)
        zoom = next
    }

    fun fit(placed: List<PlacedNode>, size: IntSize, unit: Float) {
        val left = placed.minOf { it.left }
        val right = placed.maxOf { it.right }
        val top = placed.minOf { it.top }
        val bottom = placed.maxOf { it.bottom }
        zoom = minOf(size.width / (right - left + 120), size.height / (bottom - top + 200), 1.15f * unit).coerceAtLeast(.2f * unit)
        pan = Offset(size.width / 2f, size.height / 2f) - Offset((left + right) / 2, (top + bottom) / 2) * zoom
    }

    /** Slides just enough to show [branches], without pushing [node] itself off the other edge. */
    fun reveal(branches: List<PlacedNode>, node: PlacedNode, unit: Float) {
        fun shift(low: Float, high: Float, nodeLow: Float, nodeHigh: Float, from: Float, to: Float) = when {
            high > to -> maxOf(to - high, minOf(from - nodeLow, 0f))
            low < from -> minOf(from - low, maxOf(to - nodeHigh, 0f))
            else -> 0f
        }
        val all = branches + node
        val edge = 40 * unit
        pan += Offset(
            shift(
                toScreen(all.minOf { it.left }, 0f).x, toScreen(all.maxOf { it.right }, 0f).x,
                toScreen(node.left, 0f).x, toScreen(node.right, 0f).x, edge, size.width - edge,
            ),
            shift(
                toScreen(0f, all.minOf { it.top }).y, toScreen(0f, all.maxOf { it.bottom }).y,
                toScreen(0f, node.top).y, toScreen(0f, node.bottom).y, edge, size.height - 90 * unit,
            ),
        )
    }

    fun centre(node: PlacedNode, size: IntSize, atHeight: Float = .5f) {
        pan = Offset(size.width / 2f, size.height * atHeight) - Offset(node.x, node.y) * zoom
    }
}

private fun handleAt(p: PlacedNode, root: Boolean): Offset? =
    if (root || p.childCount == 0) null else Offset(if (p.node.x < 0) p.left - HANDLE - 3 else p.right + HANDLE + 3, p.y)

@Composable
fun MapEditorScreen(map: MindMap, repo: Repository, nav: Nav) {
    val loaded = produceState<List<MapNode>?>(null) { value = repo.nodesOf(map.id) }.value ?: return
    if (loaded.none { it.parentId == null }) return
    val fonts = LocalFontFamilyResolver.current
    val text = remember { NodeText(TextMeasurer(fonts, Density(1f), LayoutDirection.Ltr, 0)) }
    val editor = remember { MapEditor(loaded, text::size) }
    var placed by remember { mutableStateOf(editor.placed()) }
    var selected by remember { mutableStateOf<String?>(null) }
    var naming by remember { mutableStateOf<Naming?>(null) }
    val view = remember { Viewport() }
    val tasks by repo.tasks.collectAsStateWithLifecycle(emptyList())
    val pages by repo.pages.collectAsStateWithLifecycle(emptyList())
    val notebooks by repo.notebooks.collectAsStateWithLifecycle(emptyList())
    val unit = LocalDensity.current.density

    fun refresh() {
        placed = editor.placed()
        if (selected != null && placed.none { it.node.id == selected }) selected = null
    }
    fun change(edit: () -> Unit) {
        edit()
        refresh()
        repo.saveMap(map.copy(title = editor.root.text, updatedAt = System.currentTimeMillis()), editor.nodes)
    }
    /** Folds or unfolds a branch in place while the rest of the map makes room, then shows what it opened. */
    fun toggle(id: String) {
        val before = placed.find { it.node.id == id } ?: return
        change { editor.toggle(id) }
        val after = placed.find { it.node.id == id } ?: return
        view.pan += Offset(before.x - after.x, before.y - after.y) * view.zoom
        if (!after.node.collapsed) view.reveal(placed.filter { it.node.parentId == id }, after, unit)
    }
    fun finishNaming() {
        val done = naming ?: return
        naming = null
        val name = done.value.text.trim()
        when {
            name.isNotEmpty() -> change { editor.setText(done.id, name, amend = done.isNew) }
            done.isNew -> { editor.cancelLast(); refresh() }
        }
    }
    fun name(id: String, isNew: Boolean) {
        val now = editor.node(id)?.text.orEmpty()
        selected = id
        naming = Naming(id, isNew, TextFieldValue(now, TextRange(0, now.length)))
    }
    fun add(create: () -> String) {
        finishNaming()
        val id = create()
        refresh()
        name(id, true)
    }
    val back = { finishNaming(); nav.mapId = null }
    BackHandler { if (naming != null) finishNaming() else if (selected != null) selected = null else back() }

    Column(Modifier.fillMaxSize()) {
        Row(Modifier.padding(4.dp), verticalAlignment = Alignment.CenterVertically) {
            ToolButton(Icons.AutoMirrored.Rounded.ArrowBack, "Haritalara dön") { back() }
            Text(
                map.title, Modifier.weight(1f).padding(horizontal = 8.dp), style = MaterialTheme.typography.titleLarge,
                maxLines = 1, overflow = TextOverflow.Ellipsis,
            )
            ToolButton(Icons.AutoMirrored.Rounded.Undo, "Geri al", remember(placed) { editor.canUndo }) {
                finishNaming(); change(editor::undo)
            }
            ToolButton(Icons.AutoMirrored.Rounded.Redo, "Yinele", remember(placed) { editor.canRedo }) {
                finishNaming(); change(editor::redo)
            }
            ToolButton(Icons.Rounded.AccountTree, "Dalları yerleştir") { finishNaming(); change(editor::tidy) }
        }
        BoxWithConstraints(Modifier.weight(1f).clipToBounds()) {
            val size = IntSize(constraints.maxWidth, constraints.maxHeight)
            view.size = size
            LaunchedEffect(Unit) {
                view.fit(placed, size, unit)
                nav.focusNodeId?.let { id ->
                    nav.focusNodeId = null
                    // The branch may sit inside a collapsed one.
                    var parent = editor.node(id)?.parentId
                    while (parent != null) {
                        val node = editor.node(parent) ?: break
                        if (node.collapsed) change { editor.toggle(node.id) }
                        parent = node.parentId
                    }
                    selected = id.takeIf { editor.node(it) != null }
                    placed.find { it.node.id == id }?.let { view.zoom = unit; view.centre(it, size) }
                }
            }
            LaunchedEffect(naming?.id, size) {
                val node = placed.find { it.node.id == naming?.id } ?: return@LaunchedEffect
                val at = view.toScreen(node.x, node.y)
                val margin = 150 * unit
                if (at.x !in margin..(size.width - margin) || at.y !in 60 * unit..(size.height - 140 * unit)) view.centre(node, size, .4f)
            }

            val taskById = remember(tasks) { tasks.associateBy { it.id } }
            val pageById = remember(pages) { pages.associateBy { it.id } }
            fun openTask(id: String?) = taskById[id]?.let { nav.editing = it }
            fun openPage(id: String?) = pageById[id]?.let { nav.openPage(it.notebookId!!, it.id) }

            var drag by remember { mutableStateOf<Drag?>(null) }
            val onTap by rememberUpdatedState { at: Offset ->
                finishNaming()
                val handle = placed.find { p ->
                    handleAt(p, p.node.parentId == null)?.let { (it - at).getDistance() < maxOf(HANDLE * 1.6f, 20 * unit / view.zoom) } == true
                }
                val hit = placed.lastOrNull { it.contains(at.x, at.y) }
                when {
                    hit != null -> {
                        val badges = badgeXs(hit)
                        when {
                            badges.first != null && at.x in badges.first!!..(badges.first!! + BADGE) && taskById[hit.node.taskId] != null ->
                                openTask(hit.node.taskId)
                            badges.second != null && at.x in badges.second!!..(badges.second!! + BADGE) && pageById[hit.node.pageId] != null ->
                                openPage(hit.node.pageId)
                            selected == hit.node.id -> name(hit.node.id, false)
                            else -> selected = hit.node.id
                        }
                    }
                    handle != null -> toggle(handle.node.id)
                    else -> selected = null
                }
            }
            val onDrop by rememberUpdatedState { d: Drag -> change { editor.moveBy(d.id, d.by.x, d.by.y) } }
            val hitTest by rememberUpdatedState { at: Offset ->
                placed.lastOrNull { it.contains(at.x, at.y, 4f) && it.node.parentId != null }?.node?.id
            }

            MapCanvas(
                placed, drag, drag?.let { d -> remember(d.id, placed) { editor.subtree(d.id) } }.orEmpty(), selected, view, text,
                taskById, pageById,
                Modifier.fillMaxSize().testTag("map").semantics { contentDescription = "Zihin haritası" }
                    .pointerInput(Unit) {
                        awaitEachGesture {
                            val down = awaitFirstDown()
                            val target = hitTest(view.toWorld(down.position))
                            var moved = false
                            var transforming = false
                            var total = Offset.Zero
                            while (true) {
                                val event = awaitPointerEvent()
                                val count = event.changes.count { it.pressed }
                                if (count == 0) break
                                if (count > 1 && !transforming) { transforming = true; drag = null }
                                val delta = event.calculatePan()
                                if (transforming) {
                                    if (count > 1) view.zoomBy(event.calculateZoom(), event.calculateCentroid(), unit)
                                    view.pan += delta
                                } else {
                                    total += delta
                                    if (!moved && total.getDistance() > viewConfiguration.touchSlop) moved = true
                                    if (moved) {
                                        if (target != null) drag = Drag(target, total / view.zoom) else view.pan += delta
                                    }
                                }
                                event.changes.forEach { if (it.positionChanged()) it.consume() }
                            }
                            val dropped = drag
                            drag = null
                            if (dropped != null) onDrop(dropped) else if (!moved && !transforming) onTap(view.toWorld(down.position))
                        }
                    },
            )

            naming?.let { current ->
                val node = placed.find { it.node.id == current.id } ?: return@let
                // The field grows away from the parent, like the branch itself.
                val side = if (node.node.parentId == null) 0f else if (node.node.x < 0) -1f else 1f
                NameField(current, view.toScreen(node.x - side * node.size.width / 2, node.y), side, { naming = current.copy(value = it) }, ::finishNaming)
            }

            Box(Modifier.align(Alignment.TopEnd).padding(8.dp)) {
                ToolButton(Icons.Rounded.CenterFocusStrong, "Haritayı sığdır") { view.fit(placed, size, unit) }
            }

            val node = placed.find { it.node.id == selected }?.node
            if (node == null) {
                if (placed.size == 1) Text(
                    "Başlamak için ortadaki konuya dokunun", Modifier.align(Alignment.BottomCenter).padding(24.dp),
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            } else BranchBar(
                node, node.parentId == null, taskById[node.taskId] != null, pageById[node.pageId] != null,
                placed.first { it.node.id == node.id }.childCount > 0, Modifier.align(Alignment.BottomCenter).padding(12.dp),
                onChild = { add { editor.addChild(node.id) } },
                onSibling = { add { editor.addSibling(node.id) } },
                onRename = { name(node.id, false) },
                onColor = { change { editor.setColor(node.id, it) } },
                onToggle = { toggle(node.id) },
                onTask = {
                    finishNaming()
                    if (openTask(node.taskId) == null) {
                        val task = Task(title = editor.node(node.id)!!.text)
                        repo.save(task)
                        change { editor.setLink(node.id, task.id, node.pageId) }
                        nav.editing = task
                    }
                },
                onPage = {
                    finishNaming()
                    if (openPage(node.pageId) == null) {
                        // Notes made from a map gather in a notebook named after it.
                        val book = notebooks.find { it.title == editor.root.text }
                            ?: Notebook(title = editor.root.text, color = notebooks.size % BranchColors.size).also(repo::save)
                        val page = Page(notebookId = book.id, title = editor.node(node.id)!!.text)
                        repo.save(page)
                        change { editor.setLink(node.id, node.taskId, page.id) }
                        nav.openPage(book.id, page.id)
                    }
                },
                onDelete = { finishNaming(); change { editor.delete(node.id) } },
            )
        }
    }
}

private data class Drag(val id: String, val by: Offset)
private data class Naming(val id: String, val isNew: Boolean, val value: TextFieldValue)

/** Left edges of the task and page badges, which follow the text. */
private fun badgeXs(p: PlacedNode): Pair<Float?, Float?> {
    val end = p.right - PAD_X
    val page = if (p.node.pageId != null) end - BADGE + 4 else null
    val task = if (p.node.taskId != null) end - BADGE * (if (page != null) 2 else 1) + 4 else null
    return task to page
}

@Composable
private fun MapCanvas(
    placed: List<PlacedNode>, drag: Drag?, dragged: Set<String>, selected: String?, view: Viewport, text: NodeText,
    tasks: Map<String, Task>, pages: Map<String, Page>, modifier: Modifier,
) {
    val scheme = MaterialTheme.colorScheme
    val dark = LocalDark.current
    val open = rememberVectorPainter(Icons.Rounded.CheckBoxOutlineBlank)
    val done = rememberVectorPainter(Icons.Rounded.CheckBox)
    val note = rememberVectorPainter(Icons.AutoMirrored.Rounded.Notes)
    val handleText = remember(text) { HashMap<String, TextLayoutResult>() }
    val fonts = LocalFontFamilyResolver.current
    val measurer = remember { TextMeasurer(fonts, Density(1f), LayoutDirection.Ltr) }

    Canvas(modifier) {
        dots(view, scheme.outlineVariant)
        withTransform({
            translate(view.pan.x, view.pan.y)
            scale(view.zoom, view.zoom, Offset.Zero)
        }) {
            val shown = placed.map { p ->
                if (drag != null && p.node.id in dragged) p.copy(x = p.x + drag.by.x, y = p.y + drag.by.y) else p
            }
            val byId = shown.associateBy { it.node.id }
            shown.forEach { p ->
                val parent = p.node.parentId?.let(byId::get) ?: return@forEach
                val side = if (p.x < parent.x) -1 else 1
                val from = if (parent.node.parentId == null) Offset(parent.x, parent.y) else Offset(parent.x + side * parent.size.width / 2, parent.y)
                drawPath(
                    link(from, Offset(p.x - side * p.size.width / 2, p.y)), branchColor(p.node.color).lighterIf(dark),
                    style = stroke(if (parent.node.parentId == null) 4.5f else 2.5f),
                )
            }
            shown.forEach { p ->
                val color = branchColor(p.node.color)
                val root = p.node.parentId == null
                val first = !root && byId[p.node.parentId]?.node?.parentId == null
                val fill = when {
                    root -> scheme.inverseSurface
                    first -> color
                    else -> color.copy(alpha = if (dark) .32f else .13f).compositeOver(scheme.surfaceContainerLowest)
                }
                val ink = if (root) scheme.inverseOnSurface else if (first) Color.White else scheme.onSurface
                val topLeft = Offset(p.left, p.top)
                val size = Size(p.size.width, p.size.height)
                val radius = CornerRadius(if (root) size.height / 2 else 14f)
                if (p.node.id == selected) drawRoundRect(
                    scheme.primary, topLeft - Offset(5f, 5f), Size(size.width + 10, size.height + 10),
                    CornerRadius(radius.x + 5), Stroke(2.5f),
                )
                drawRoundRect(fill, topLeft, size, radius)
                val layout = text.layout(p.node)
                drawText(layout, ink, Offset(p.left + if (root) PAD_X + 8 else PAD_X, p.y - layout.size.height / 2f))
                val (taskX, pageX) = badgeXs(p)
                tasks[p.node.taskId]?.let { badge(if (it.status == Status.DONE) done else open, taskX!!, p.y, ink) }
                pages[p.node.pageId]?.let { badge(note, pageX!!, p.y, ink) }
                handleAt(p, root)?.let { at ->
                    drawCircle(scheme.background, HANDLE + 1.5f, at)
                    drawCircle(color.lighterIf(dark), HANDLE, at, style = Stroke(2f))
                    val label = if (p.node.collapsed) "${p.childCount}" else "−"
                    val sign = handleText.getOrPut(label) { measurer.measure(label, TextStyle(fontSize = 12.sp, fontWeight = FontWeight.Bold)) }
                    drawText(sign, color.lighterIf(dark), at - Offset(sign.size.width / 2f, sign.size.height / 2f))
                }
            }
        }
    }
}

private fun Color.lighterIf(dark: Boolean) = if (dark) Color.White.copy(alpha = .4f).compositeOver(this) else this

private fun DrawScope.badge(painter: VectorPainter, x: Float, y: Float, tint: Color) =
    translate(x, y - 10) { with(painter) { draw(Size(20f, 20f), colorFilter = ColorFilter.tint(tint)) } }

private fun DrawScope.dots(view: Viewport, color: Color) {
    var step = 40 * view.zoom
    while (step < 28.dp.toPx()) step *= 2
    var x = view.pan.x.mod(step)
    while (x < size.width) {
        var y = view.pan.y.mod(step)
        while (y < size.height) {
            drawCircle(color, 1.2.dp.toPx(), Offset(x, y))
            y += step
        }
        x += step
    }
}

@Composable
private fun NameField(naming: Naming, at: Offset, side: Float, onChange: (TextFieldValue) -> Unit, onDone: () -> Unit) {
    val scheme = MaterialTheme.colorScheme
    val focus = remember(naming.id) { FocusRequester() }
    Box(
        Modifier.offset { IntOffset((at.x - 130.dp.toPx() * (1 - side)).toInt(), (at.y - 24.dp.toPx()).toInt()) }.width(260.dp)
            .background(scheme.surfaceContainerLowest, MaterialTheme.shapes.medium)
            .border(2.dp, scheme.primary, MaterialTheme.shapes.medium).padding(14.dp, 12.dp),
    ) {
        BasicTextField(
            naming.value, { onChange(it.copy(text = it.text.replace('\n', ' '))) },
            Modifier.focusRequester(focus).semantics { contentDescription = "Dal adı" },
            textStyle = TextStyle(color = scheme.onSurface, fontSize = 16.sp), cursorBrush = SolidColor(scheme.primary), maxLines = 5,
            keyboardOptions = KeyboardOptions(KeyboardCapitalization.Sentences, imeAction = ImeAction.Done),
            keyboardActions = KeyboardActions { onDone() }, singleLine = true,
        )
        if (naming.value.text.isEmpty()) Text("Dal adı", color = scheme.outline)
    }
    LaunchedEffect(naming.id) { focus.requestFocus() }
}

@Composable
private fun BarText(text: String) = Text(text, Modifier.padding(start = 6.dp))

@Composable
private fun BranchBar(
    node: MapNode, isRoot: Boolean, hasTask: Boolean, hasPage: Boolean, hasChildren: Boolean, modifier: Modifier,
    onChild: () -> Unit, onSibling: () -> Unit, onRename: () -> Unit, onColor: (Int) -> Unit, onToggle: () -> Unit,
    onTask: () -> Unit, onPage: () -> Unit, onDelete: () -> Unit,
) {
    Surface(modifier, MaterialTheme.shapes.large, MaterialTheme.colorScheme.surfaceContainerHigh, shadowElevation = 6.dp) {
        Row(Modifier.horizontalScroll(rememberScrollState()).padding(6.dp), verticalAlignment = Alignment.CenterVertically) {
            TextButton(onChild) { Icon(Icons.Rounded.SubdirectoryArrowRight, null); BarText("Alt dal") }
            if (!isRoot) TextButton(onSibling) { Icon(Icons.Rounded.VerticalAlignBottom, null); BarText("Yan dal") }
            TextButton(onTask) { Icon(Icons.Rounded.AddTask, null); BarText(if (hasTask) "Göreve git" else "Görev yap") }
            TextButton(onPage) { Icon(Icons.AutoMirrored.Rounded.NoteAdd, null); BarText(if (hasPage) "Nota git" else "Not yap") }
            VerticalDivider(Modifier.height(28.dp).padding(horizontal = 4.dp))
            ToolButton(Icons.Rounded.Edit, "Adını değiştir", onClick = onRename)
            if (!isRoot) {
                if (hasChildren) ToolButton(
                    if (node.collapsed) Icons.Rounded.UnfoldMore else Icons.Rounded.UnfoldLess,
                    if (node.collapsed) "Dalı aç" else "Dalı daralt", onClick = onToggle,
                )
                ToolButton(Icons.Rounded.Delete, "Dalı sil", onClick = onDelete)
                BranchColors.forEachIndexed { i, color -> ColorDot(color, "Renk ${i + 1}", node.color == i) { onColor(i) } }
            }
        }
    }
}
