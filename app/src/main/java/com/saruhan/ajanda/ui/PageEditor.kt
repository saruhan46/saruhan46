package com.saruhan.ajanda.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.ScrollState
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.Redo
import androidx.compose.material.icons.automirrored.rounded.Undo
import androidx.compose.material.icons.outlined.TouchApp
import androidx.compose.material.icons.rounded.BorderColor
import androidx.compose.material.icons.rounded.Edit
import androidx.compose.material.icons.rounded.GridOn
import androidx.compose.material.icons.rounded.LineWeight
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.VerticalDivider
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.Stable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.scale
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.input.pointer.PointerEventPass
import androidx.compose.ui.input.pointer.PointerId
import androidx.compose.ui.input.pointer.PointerInputChange
import androidx.compose.ui.input.pointer.PointerType
import androidx.compose.ui.input.pointer.isPrimaryPressed
import androidx.compose.ui.input.pointer.isSecondaryPressed
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.vectorResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextRange
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.text.style.LineHeightStyle
import androidx.compose.ui.text.style.TextDirection
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.saruhan.ajanda.R
import com.saruhan.ajanda.core.InkChange
import com.saruhan.ajanda.core.InkHistory
import com.saruhan.ajanda.core.InkPoint
import com.saruhan.ajanda.core.Page
import com.saruhan.ajanda.core.Paper
import com.saruhan.ajanda.core.Stroke
import com.saruhan.ajanda.core.decodePoints
import com.saruhan.ajanda.core.encodePoints
import com.saruhan.ajanda.core.hitsStroke
import com.saruhan.ajanda.core.t
import com.saruhan.ajanda.core.widthAt
import com.saruhan.ajanda.data.Repository
import kotlin.math.hypot

/** Every page is this wide in its own units, so ink and text stay aligned at any size or rotation. */
private const val PAGE_WIDTH = 720f
private const val LINE = 32f
private const val MARGIN_TOP = 24f
private const val ERASER = 10f

enum class InkTool { PEN, HIGHLIGHTER, ERASER }

private val Widths get() = listOf(1.6f to t("İnce"), 2.6f to t("Orta"), 4.5f to t("Kalın"))

/** The chosen pen; shared by all pages while the app is open. */
@Stable
class PenState {
    var tool by mutableStateOf(InkTool.PEN)
    var color by mutableIntStateOf(0)
    var width by mutableStateOf(Widths[1].first)
}

private class Ink(val stroke: Stroke) {
    val points = decodePoints(stroke.points)
    val path = if (stroke.highlighter) centrePath(points) else outlinePath(points, stroke.width)
}

@Stable
class PageState(page: Page, strokes: List<Stroke>, private val repo: Repository, private val onChange: (PageState) -> Unit = {}) {
    var revision = 0
        private set
    var page by mutableStateOf(page)
        private set
    var strokes by mutableStateOf(strokes)
        private set
    val live = mutableStateListOf<InkPoint>()
    private val history = InkHistory()
    private val cache = HashMap<String, Ink>()
    private var erased = mutableListOf<Stroke>()

    var canUndo by mutableStateOf(false)
        private set
    var canRedo by mutableStateOf(false)
        private set
    val inkBottom: Float get() = strokes.maxOfOrNull { s -> ink(s).points.maxOf { it.y } } ?: 0f

    private fun ink(stroke: Stroke) = cache.getOrPut(stroke.id) { Ink(stroke) }
    fun path(stroke: Stroke) = ink(stroke).path

    fun update(change: (Page) -> Page) {
        val next = change(page)
        if (next == page) return
        page = next
        repo.save(next)
        changed()
    }

    private fun changed() {
        revision++
        onChange(this)
    }

    private fun apply(change: InkChange) {
        strokes = change.applyTo(strokes)
        repo.changeInk(page, change)
        canUndo = history.canUndo
        canRedo = history.canRedo
        changed()
    }

    fun undo() = history.undo()?.let(::apply)
    fun redo() = history.redo()?.let(::apply)

    fun extend(point: InkPoint) {
        val last = live.lastOrNull()
        if (last == null || hypot(last.x - point.x, last.y - point.y) > 0.8f) live += point
    }

    fun finish(pen: PenState) {
        if (live.isEmpty()) return
        val points = encodePoints(live.toList())
        live.clear()
        draw(points, pen.color, pen.width, pen.tool == InkTool.HIGHLIGHTER)
    }

    fun draw(points: String, color: Int, width: Float, highlighter: Boolean): Stroke {
        val stroke = Stroke(
            pageId = page.id, position = (strokes.lastOrNull()?.position ?: 0) + 1, color = color,
            width = width, highlighter = highlighter, points = points,
        )
        val change = InkChange(added = listOf(stroke))
        history.record(change)
        apply(change)
        return stroke
    }

    fun remove(ids: Set<String>) {
        val gone = strokes.filter { it.id in ids }
        if (gone.isEmpty()) return
        val change = InkChange(removed = gone)
        history.record(change)
        apply(change)
    }

    fun erase(x: Float, y: Float) {
        val hit = strokes.filter { hitsStroke(ink(it).points, x, y, ERASER + it.width / 2) }
        if (hit.isEmpty()) return
        erased += hit
        strokes = strokes - hit.toSet()
    }

    fun finishErase() {
        if (erased.isEmpty()) return
        val change = InkChange(removed = erased.toList())
        erased = mutableListOf()
        history.record(change)
        apply(change)
    }
}

@Composable
fun rememberPageState(id: String): PageState? {
    val editors = LocalEditors.current
    return produceState<PageState?>(null, id) { value = editors.pages.open(id) }.value
}

@Composable
fun PageEditor(state: PageState, pen: PenState, settings: Settings, modifier: Modifier = Modifier) {
    Column(modifier) {
        PageToolbar(state, pen, settings)
        PageSurface(state, pen, settings, Modifier.weight(1f))
    }
}

@Composable
private fun PageToolbar(state: PageState, pen: PenState, settings: Settings) {
    val colors = inkColors()
    Row(
        Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        ToolButton(Icons.Rounded.Edit, t("Kalem"), selected = pen.tool == InkTool.PEN) { pen.tool = InkTool.PEN }
        ToolButton(Icons.Rounded.BorderColor, t("Fosforlu kalem"), selected = pen.tool == InkTool.HIGHLIGHTER) {
            pen.tool = InkTool.HIGHLIGHTER
        }
        ToolButton(ImageVector.vectorResource(R.drawable.ic_eraser), t("Silgi"), selected = pen.tool == InkTool.ERASER) { pen.tool = InkTool.ERASER }
        ToolButton(Icons.Outlined.TouchApp, t("Parmakla çiz"), selected = settings.fingerDraws) {
            settings.fingerDraws = !settings.fingerDraws
        }
        VerticalDivider(Modifier.heightIn(max = 28.dp).padding(horizontal = 6.dp))
        colors.forEachIndexed { i, color ->
            ColorDot(color, InkNames[i], pen.color == i) {
                pen.color = i
                if (pen.tool == InkTool.ERASER) pen.tool = InkTool.PEN
            }
        }
        Menu(Icons.Rounded.LineWeight, t("Kalınlık"), Widths, { it.second }, { it.first == pen.width }) { pen.width = it.first }
        VerticalDivider(Modifier.heightIn(max = 28.dp).padding(horizontal = 6.dp))
        ToolButton(Icons.AutoMirrored.Rounded.Undo, t("Çizimi geri al"), state.canUndo) { state.undo() }
        ToolButton(Icons.AutoMirrored.Rounded.Redo, t("Çizimi yinele"), state.canRedo) { state.redo() }
        Menu(Icons.Rounded.GridOn, t("Kâğıt"), Paper.entries, { it.label }, { it == state.page.paper }) { paper ->
            state.update { it.copy(paper = paper) }
        }
    }
}

@Composable
private fun <T> Menu(
    icon: ImageVector, label: String, items: List<T>,
    name: (T) -> String, selected: (T) -> Boolean, onPick: (T) -> Unit,
) {
    var open by remember { mutableStateOf(false) }
    Box {
        ToolButton(icon, label) { open = true }
        DropdownMenu(open, { open = false }) {
            items.forEach { item ->
                DropdownMenuItem(
                    { Text(name(item), color = if (selected(item)) MaterialTheme.colorScheme.primary else Color.Unspecified) },
                    { onPick(item); open = false },
                )
            }
        }
    }
}

@Composable
private fun PageSurface(state: PageState, pen: PenState, settings: Settings, modifier: Modifier) {
    val scheme = MaterialTheme.colorScheme
    val colors = inkColors()
    BoxWithConstraints(
        modifier.fillMaxWidth().clip(MaterialTheme.shapes.medium)
            .background(scheme.surfaceContainerLowest)
            .border(1.5.dp, Brush.linearGradient(listOf(neon(0), neon(2).copy(alpha = .35f), neon(4))), MaterialTheme.shapes.medium),
    ) {
        val unit = constraints.maxWidth / PAGE_WIDTH
        val viewport = constraints.maxHeight / unit
        val scroll = rememberScrollState()
        // The page itself is the same in every language, so that text stays beside its ink.
        CompositionLocalProvider(LocalDensity provides Density(unit, 1f), LocalLayoutDirection provides LayoutDirection.Ltr) {
            Box(Modifier.fillMaxSize().verticalScroll(scroll)) {
                Box(
                    Modifier.fillMaxWidth().heightIn(min = maxOf(viewport, state.inkBottom + 360f).dp).clipToBounds()
                        .testTag("page").inkInput(state, pen, settings, scroll, unit),
                ) {
                    PaperLines(state.page.paper, scheme.outlineVariant, unit, Modifier.matchParentSize())
                    PageText(state, Modifier.fillMaxWidth().heightIn(min = maxOf(viewport, state.inkBottom + 360f).dp))
                    Canvas(Modifier.matchParentSize()) {
                        scale(unit, Offset.Zero) {
                            state.strokes.forEach { ink(state.path(it), colors[it.color.mod(colors.size)], it.width, it.highlighter) }
                        }
                    }
                    Canvas(Modifier.matchParentSize()) {
                        if (state.live.isEmpty()) return@Canvas
                        val points = state.live.toList()
                        val highlighter = pen.tool == InkTool.HIGHLIGHTER
                        scale(unit, Offset.Zero) {
                            val path = if (highlighter) centrePath(points) else outlinePath(points, pen.width)
                            ink(path, colors[pen.color], pen.width, highlighter)
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun PageText(state: PageState, modifier: Modifier) {
    val scheme = MaterialTheme.colorScheme
    var typed by remember(state) { mutableStateOf(TextFieldValue(state.page.text)) }
    // Text can also come from the web.
    val value = if (typed.text == state.page.text) typed else TextFieldValue(state.page.text, TextRange(typed.selection.end.coerceAtMost(state.page.text.length)))
    BasicTextField(
        value,
        {
            typed = it
            state.update { page -> page.copy(text = it.text) }
        },
        modifier.semantics { contentDescription = t("Sayfa metni") },
        textStyle = TextStyle(
            color = scheme.onSurface, fontSize = 18.sp, lineHeight = LINE.sp, textDirection = TextDirection.Content,
            lineHeightStyle = LineHeightStyle(LineHeightStyle.Alignment.Center, LineHeightStyle.Trim.None),
        ),
        cursorBrush = SolidColor(scheme.primary),
        keyboardOptions = KeyboardOptions(KeyboardCapitalization.Sentences),
        decorationBox = { field ->
            Box(Modifier.padding(start = 40.dp, end = 32.dp, top = MARGIN_TOP.dp, bottom = 48.dp)) {
                if (value.text.isEmpty() && state.strokes.isEmpty() && state.live.isEmpty()) Text(
                    t("Yazmak için dokunun ya da kalemle çizin"), color = scheme.outline, fontSize = 18.sp, lineHeight = LINE.sp,
                )
                field()
            }
        },
    )
}

@Composable
private fun PaperLines(paper: Paper, color: Color, unit: Float, modifier: Modifier) = Canvas(modifier) {
    val step = LINE * unit
    val top = (MARGIN_TOP - 4) * unit
    val rows = generateSequence(top + step) { it + step }.takeWhile { it < size.height }
    val columns = generateSequence(step / 2) { it + step }.takeWhile { it < size.width }
    when (paper) {
        Paper.BLANK -> Unit
        Paper.LINED -> rows.forEach { drawLine(color, Offset(0f, it), Offset(size.width, it), unit) }
        Paper.GRID -> {
            rows.forEach { drawLine(color, Offset(0f, it), Offset(size.width, it), unit * .8f) }
            columns.forEach { drawLine(color, Offset(it, 0f), Offset(it, size.height), unit * .8f) }
        }
        Paper.DOTTED -> rows.forEach { y -> columns.forEach { x -> drawCircle(color, unit * 1.5f, Offset(x, y)) } }
    }
}

private fun DrawScope.ink(path: Path, color: Color, width: Float, highlighter: Boolean) {
    if (highlighter) drawPath(
        path, color.copy(alpha = .3f),
        style = androidx.compose.ui.graphics.drawscope.Stroke(width * 6, cap = StrokeCap.Round, join = StrokeJoin.Round),
    ) else drawPath(path, color)
}

private fun centrePath(points: List<InkPoint>) = Path().apply {
    val first = points.first()
    moveTo(first.x, first.y)
    if (points.size == 1) lineTo(first.x + .1f, first.y)
    smoothThrough(points.map { Offset(it.x, it.y) })
}

private fun Path.smoothThrough(points: List<Offset>) {
    for (i in 1 until points.size - 1) {
        val mid = (points[i] + points[i + 1]) / 2f
        quadraticTo(points[i].x, points[i].y, mid.x, mid.y)
    }
    if (points.size > 1) lineTo(points.last().x, points.last().y)
}

/** A filled outline whose width follows pen pressure. */
private fun outlinePath(points: List<InkPoint>, width: Float) = Path().apply {
    fun cap(p: InkPoint) = addOval(Rect(Offset(p.x, p.y), widthAt(p, width) / 2), Path.Direction.Clockwise)
    cap(points.first())
    if (points.size == 1) return@apply
    cap(points.last())
    val left = ArrayList<Offset>(points.size)
    val right = ArrayList<Offset>(points.size)
    points.forEachIndexed { i, p ->
        val a = points[maxOf(i - 1, 0)]
        val b = points[minOf(i + 1, points.lastIndex)]
        val length = hypot(b.x - a.x, b.y - a.y).coerceAtLeast(.001f)
        val half = widthAt(p, width) / 2
        // Clockwise like the caps, so the caps and body merge instead of cutting holes in each other.
        val normal = Offset((b.y - a.y) / length * half, -(b.x - a.x) / length * half)
        left += Offset(p.x, p.y) + normal
        right += Offset(p.x, p.y) - normal
    }
    right.reverse()
    moveTo(left.first().x, left.first().y)
    smoothThrough(left)
    lineTo(right.first().x, right.first().y)
    smoothThrough(right)
    close()
}

/**
 * Takes pen input before the text field and scrolling see it. Fingers pass through to them unless
 * "Parmakla çiz" is on; then one finger draws and two scroll.
 */
private fun Modifier.inkInput(state: PageState, pen: PenState, settings: Settings, scroll: ScrollState, unit: Float) =
    pointerInput(state, unit) {
        awaitPointerEventScope {
            var active: PointerId? = null
            var erasing = false
            var twoFinger = false
            fun put(change: PointerInputChange) {
                change.historical.forEach { h ->
                    if (erasing) state.erase(h.position.x / unit, h.position.y / unit)
                    else state.extend(InkPoint(h.position.x / unit, h.position.y / unit, pressure(change)))
                }
                val x = change.position.x / unit
                val y = change.position.y / unit
                if (erasing) state.erase(x, y) else state.extend(InkPoint(x, y, pressure(change)))
            }
            fun finish() {
                if (erasing) state.finishErase() else state.finish(pen)
                active = null
            }
            state.live.clear()
            while (true) {
                val event = awaitPointerEvent(PointerEventPass.Initial)
                val touches = event.changes.filter { it.type == PointerType.Touch && it.pressed }
                if (twoFinger) {
                    if (touches.size >= 2) scroll.dispatchRawDelta(
                        -touches.map { it.position.y - it.previousPosition.y }.average().toFloat(),
                    )
                    event.changes.forEach { it.consume() }
                    twoFinger = touches.isNotEmpty()
                    continue
                }
                val current = event.changes.find { it.id == active }
                if (current == null) {
                    if (active != null) finish()
                    val down = event.changes.find { c ->
                        c.pressed && !c.previousPressed && !c.isConsumed &&
                            (c.isPen() || settings.fingerDraws && c.type == PointerType.Touch)
                    } ?: continue
                    active = down.id
                    erasing = pen.tool == InkTool.ERASER || down.type == PointerType.Eraser ||
                        down.isPen() && (event.buttons.isPrimaryPressed || event.buttons.isSecondaryPressed) // barrel buttons
                    put(down)
                } else if (!current.pressed) {
                    finish()
                } else if (!current.isPen() && touches.size >= 2) {
                    state.live.clear()
                    if (erasing) state.finishErase()
                    active = null
                    twoFinger = true
                } else {
                    put(current)
                }
                // Also swallows a palm resting on the page while the pen is down.
                event.changes.forEach { it.consume() }
            }
        }
    }

private fun PointerInputChange.isPen() = type == PointerType.Stylus || type == PointerType.Eraser

private fun pressure(change: PointerInputChange) =
    if (change.type == PointerType.Stylus) change.pressure.coerceIn(0f, 1f) else .5f
