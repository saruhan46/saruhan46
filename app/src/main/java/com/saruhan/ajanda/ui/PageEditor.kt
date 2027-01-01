package com.saruhan.ajanda.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.ScrollState
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.gestures.ScrollableDefaults
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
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
import androidx.compose.material.icons.automirrored.rounded.FormatIndentDecrease
import androidx.compose.material.icons.automirrored.rounded.FormatIndentIncrease
import androidx.compose.material.icons.automirrored.rounded.FormatListBulleted
import androidx.compose.material.icons.automirrored.rounded.Redo
import androidx.compose.material.icons.automirrored.rounded.Undo
import androidx.compose.material.icons.outlined.PanTool
import androidx.compose.material.icons.outlined.TouchApp
import androidx.compose.material.icons.rounded.AccountTree
import androidx.compose.material.icons.rounded.BorderColor
import androidx.compose.material.icons.rounded.Edit
import androidx.compose.material.icons.rounded.FormatListNumbered
import androidx.compose.material.icons.rounded.GridOn
import androidx.compose.material.icons.rounded.LineWeight
import androidx.compose.material.icons.rounded.NorthWest
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.FilledTonalIconButton
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.VerticalDivider
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.Stable
import androidx.compose.runtime.derivedStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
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
import androidx.compose.ui.graphics.drawscope.translate
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.input.key.Key
import androidx.compose.ui.input.key.KeyEventType
import androidx.compose.ui.input.key.isShiftPressed
import androidx.compose.ui.input.key.key
import androidx.compose.ui.input.key.onPreviewKeyEvent
import androidx.compose.ui.input.key.type
import androidx.compose.ui.input.pointer.PointerEventPass
import androidx.compose.ui.input.pointer.PointerId
import androidx.compose.ui.input.pointer.PointerInputChange
import androidx.compose.ui.input.pointer.PointerType
import androidx.compose.ui.input.pointer.isPrimaryPressed
import androidx.compose.ui.input.pointer.isSecondaryPressed
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.input.pointer.util.VelocityTracker
import androidx.compose.ui.layout.Layout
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
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.Velocity
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.saruhan.ajanda.R
import com.saruhan.ajanda.core.InkChange
import com.saruhan.ajanda.core.InkHistory
import com.saruhan.ajanda.core.InkPoint
import com.saruhan.ajanda.core.ListKind
import com.saruhan.ajanda.core.Page
import com.saruhan.ajanda.core.Paper
import com.saruhan.ajanda.core.Stroke
import com.saruhan.ajanda.core.Typed
import com.saruhan.ajanda.core.decodePoints
import com.saruhan.ajanda.core.encodePoints
import com.saruhan.ajanda.core.hitsStroke
import com.saruhan.ajanda.core.listKind
import com.saruhan.ajanda.core.shiftList
import com.saruhan.ajanda.core.t
import com.saruhan.ajanda.core.toggleList
import com.saruhan.ajanda.core.typedInList
import com.saruhan.ajanda.core.widthAt
import com.saruhan.ajanda.data.Repository
import kotlin.math.ceil
import kotlin.math.floor
import kotlin.math.hypot
import kotlinx.coroutines.launch

/** Every page is this wide in its own units, so ink and text stay aligned at any size or rotation. */
private const val PAGE_WIDTH = 720f
private const val LINE = 32f
private const val MARGIN_TOP = 24f
private const val ERASER = 10f
/** The most a text field can be asked to measure, in pixels; its own words may still be longer. */
private const val LONGEST = 200_000

enum class InkTool { HAND, PEN, HIGHLIGHTER, ERASER }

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
    /** Everything the stroke can colour. */
    val bounds = (stroke.width * if (stroke.highlighter) 3 else 1).let { edge ->
        Rect(points.minOf { it.x } - edge, points.minOf { it.y } - edge, points.maxOf { it.x } + edge, points.maxOf { it.y } + edge)
    }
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
    /** The far corner of what is drawn. */
    val inkEnd by derivedStateOf { this.strokes.fold(Offset.Zero) { end, s -> ink(s).bounds.let { Offset(maxOf(end.x, it.right), maxOf(end.y, it.bottom)) } } }
    /** The text with its cursor, which starts out behind the last word. */
    private var typed by mutableStateOf(TextFieldValue(page.text, TextRange(page.text.length)))
    /** Text can also come from the web. */
    val text get() = page.text.let { if (typed.text == it) typed else TextFieldValue(it, TextRange(typed.selection.end.coerceAtMost(it.length))) }

    fun type(value: TextFieldValue) {
        val before = text.typed()
        val after = value.typed()
        val next = after.typedInList(before)
        if (next == after) show(value) else show(next)
    }

    /** Applies a list command to the selected lines. */
    fun list(change: Typed.() -> Typed) = show(text.typed().change())

    private fun show(next: Typed) = show(TextFieldValue(next.text, TextRange(next.start, next.end)))
    private fun show(value: TextFieldValue) {
        typed = value
        update { it.copy(text = value.text) }
    }

    private fun ink(stroke: Stroke) = cache.getOrPut(stroke.id) { Ink(stroke) }
    fun path(stroke: Stroke) = ink(stroke).path
    fun shows(stroke: Stroke, area: Rect) = ink(stroke).bounds.overlaps(area)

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

private fun TextFieldValue.typed() = Typed(text, selection.min, selection.max)

@Composable
fun rememberPageState(id: String): PageState? {
    val editors = LocalEditors.current
    return produceState<PageState?>(null, id) { value = editors.pages.open(id) }.value
}

@Composable
fun PageEditor(state: PageState, pen: PenState, settings: Settings, modifier: Modifier = Modifier) {
    val focus = remember { FocusRequester() }
    Column(modifier) {
        PageToolbar(state, pen, settings, focus)
        // Another page is seen from its own beginning.
        key(state) { PageSurface(state, pen, settings, focus, Modifier.weight(1f)) }
    }
}

@Composable
private fun PageToolbar(state: PageState, pen: PenState, settings: Settings, focus: FocusRequester) {
    // Beside each other where there is room, or else the lists below, where they are still in sight.
    FlowRow(Modifier.fillMaxWidth().padding(vertical = 4.dp)) {
        InkTools(state, pen, settings)
        ListTools(state, focus)
    }
}

@Composable
private fun InkTools(state: PageState, pen: PenState, settings: Settings) {
    val colors = inkColors()
    Row(Modifier.horizontalScroll(rememberScrollState()), verticalAlignment = Alignment.CenterVertically) {
        ToolButton(Icons.Outlined.PanTool, t("Sayfayı gezdir"), selected = pen.tool == InkTool.HAND) { pen.tool = InkTool.HAND }
        ToolButton(Icons.Rounded.Edit, t("Kalem"), selected = pen.tool == InkTool.PEN) { pen.tool = InkTool.PEN }
        ToolButton(Icons.Rounded.BorderColor, t("Fosforlu kalem"), selected = pen.tool == InkTool.HIGHLIGHTER) {
            pen.tool = InkTool.HIGHLIGHTER
        }
        ToolButton(ImageVector.vectorResource(R.drawable.ic_eraser), t("Silgi"), selected = pen.tool == InkTool.ERASER) { pen.tool = InkTool.ERASER }
        val fingerDraws = settings.fingerDraws && pen.tool != InkTool.HAND
        ToolButton(Icons.Outlined.TouchApp, t("Parmakla çiz"), selected = fingerDraws) {
            settings.fingerDraws = !fingerDraws
            if (pen.tool == InkTool.HAND) pen.tool = InkTool.PEN
        }
        VerticalDivider(Modifier.heightIn(max = 28.dp).padding(horizontal = 6.dp))
        colors.forEachIndexed { i, color ->
            ColorDot(color, InkNames[i], pen.color == i) {
                pen.color = i
                if (pen.tool == InkTool.ERASER || pen.tool == InkTool.HAND) pen.tool = InkTool.PEN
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
private fun ListTools(state: PageState, focus: FocusRequester) {
    Row(Modifier.horizontalScroll(rememberScrollState()), verticalAlignment = Alignment.CenterVertically) {
        val kind = state.text.typed().listKind()
        fun list(change: Typed.() -> Typed) { state.list(change); focus.requestFocus() }
        for ((each, icon, label) in ListButtons) ToolButton(icon, label, selected = kind == each) { list { toggleList(each) } }
        ToolButton(Icons.AutoMirrored.Rounded.FormatIndentDecrease, t("Girintiyi azalt"), kind != null) { list { shiftList(-1) } }
        ToolButton(Icons.AutoMirrored.Rounded.FormatIndentIncrease, t("Girintiyi artır"), kind != null) { list { shiftList(1) } }
    }
}

private val ListButtons get() = listOf(
    Triple(ListKind.BULLET, Icons.AutoMirrored.Rounded.FormatListBulleted, t("Madde işaretleri")),
    Triple(ListKind.NUMBER, Icons.Rounded.FormatListNumbered, t("Numaralandırma")),
    Triple(ListKind.OUTLINE, Icons.Rounded.AccountTree, t("Çok düzeyli liste")),
)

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

/** How far a page reaches: past its contents and past what is in view, so that scrolling never meets an end. */
private fun reach(scrolled: Int, view: Int, contents: Float) = maxOf(contents.toInt() + view / 2, (scrolled / view + 3) * view)

@Composable
private fun PageSurface(state: PageState, pen: PenState, settings: Settings, focus: FocusRequester, modifier: Modifier) {
    val scheme = MaterialTheme.colorScheme
    val colors = inkColors()
    BoxWithConstraints(
        modifier.fillMaxWidth().clip(MaterialTheme.shapes.medium)
            .background(scheme.surfaceContainerLowest)
            .border(1.5.dp, Brush.linearGradient(listOf(neon(0), neon(2).copy(alpha = .35f), neon(4))), MaterialTheme.shapes.medium),
    ) {
        val viewWidth = constraints.maxWidth.coerceAtLeast(1)
        val viewHeight = constraints.maxHeight.coerceAtLeast(1)
        // Lines of text are whole pixels high. So are the paper's, or the two would drift apart down the page.
        val unit = floor(viewWidth * LINE / PAGE_WIDTH).coerceAtLeast(1f) / LINE
        val across = rememberScrollState()
        val down = rememberScrollState()
        // The journal keeps its width, as swiping sideways there turns to another day.
        val wide = state.page.notebookId != null
        val width by remember(state, viewWidth, wide) {
            derivedStateOf { if (wide) reach(across.value, viewWidth, state.inkEnd.x * unit) else viewWidth }
        }
        val height by remember(state, viewHeight, unit) { derivedStateOf { reach(down.value, viewHeight, state.inkEnd.y * unit) } }
        fun DrawScope.onPage(draw: DrawScope.() -> Unit) = translate(-across.value.toFloat(), -down.value.toFloat()) { scale(unit, Offset.Zero, draw) }
        val scope = rememberCoroutineScope()
        val fling = ScrollableDefaults.flingBehavior()
        fun glide(velocity: Velocity) {
            scope.launch { across.scroll { with(fling) { performFling(-velocity.x) } } }
            scope.launch { down.scroll { with(fling) { performFling(-velocity.y) } } }
        }
        // The page itself is the same in every language, so that text stays beside its ink.
        CompositionLocalProvider(LocalDensity provides Density(unit, 1f), LocalLayoutDirection provides LayoutDirection.Ltr) {
            Layout(
                {
                    PaperLines(state.page.paper, scheme.outlineVariant, unit, across, down)
                    Canvas(Modifier) {
                        val area = Rect(Offset(across.value / unit, down.value / unit), size / unit)
                        onPage { state.strokes.forEach { if (state.shows(it, area)) ink(state.path(it), colors[it.color.mod(colors.size)], it.width, it.highlighter) } }
                    }
                    Canvas(Modifier) {
                        if (state.live.isEmpty()) return@Canvas
                        val points = state.live.toList()
                        val highlighter = pen.tool == InkTool.HIGHLIGHTER
                        onPage {
                            val path = if (highlighter) centrePath(points) else outlinePath(points, pen.width)
                            ink(path, colors[pen.color], pen.width, highlighter)
                        }
                    }
                    PageText(state, focus)
                },
                Modifier.fillMaxSize().verticalScroll(down).horizontalScroll(across).testTag("page")
                    .inkInput(state, pen, settings, wide, across, down, unit, ::glide),
            ) { (paper, ink, live, text), _ ->
                // Only the text is as long as the page; the rest covers just what is in view.
                val view = Constraints.fixed(viewWidth, viewHeight)
                val seen = listOf(paper, ink, live).map { it.measure(view) }
                val words = text.measure(Constraints(viewWidth, viewWidth, height.coerceAtMost(LONGEST)))
                layout(width, maxOf(height, words.height)) {
                    seen[0].place(across.value, down.value)
                    words.place(0, 0)
                    seen[1].place(across.value, down.value)
                    seen[2].place(across.value, down.value)
                }
            }
        }
        ScrollBars(wide, across, down, scheme.outline)
        val away by remember(viewHeight) { derivedStateOf { across.value > 0 || down.value > viewHeight } }
        if (away) {
            FilledTonalIconButton(
                { scope.launch { across.animateScrollTo(0) }; scope.launch { down.animateScrollTo(0) } },
                Modifier.align(Alignment.BottomEnd).padding(12.dp),
            ) { Icon(Icons.Rounded.NorthWest, t("Sayfanın başına dön")) }
        }
    }
}

/** Shows where on the page the view is; on lined paper nothing else tells that it moved sideways. */
@Composable
private fun BoxScope.ScrollBars(wide: Boolean, across: ScrollState, down: ScrollState, color: Color) = Canvas(Modifier.matchParentSize()) {
    val edge = 5.dp.toPx()
    val inset = 14.dp.toPx()
    fun bar(scroll: ScrollState, view: Float, at: (Float) -> Offset) {
        if (scroll.maxValue == 0 || scroll.maxValue == Int.MAX_VALUE) return
        val track = view - 2 * inset
        val length = (track * view / (view + scroll.maxValue)).coerceAtLeast(24.dp.toPx())
        val start = inset + (track - length) * scroll.value / scroll.maxValue
        drawLine(color.copy(alpha = .6f), at(start), at(start + length), 4.dp.toPx(), StrokeCap.Round)
    }
    if (wide) bar(across, size.width) { Offset(it, size.height - edge) }
    bar(down, size.height) { Offset(size.width - edge, it) }
}

@Composable
private fun PageText(state: PageState, focus: FocusRequester) {
    val scheme = MaterialTheme.colorScheme
    val value = state.text
    BasicTextField(
        value,
        state::type,
        Modifier.focusRequester(focus).onPreviewKeyEvent {
            // Elsewhere the key goes on to the next field as usual.
            if (it.key != Key.Tab || state.text.typed().listKind() == null) return@onPreviewKeyEvent false
            if (it.type == KeyEventType.KeyDown) state.list { shiftList(if (it.isShiftPressed) -1 else 1) }
            true
        }.semantics { contentDescription = t("Sayfa metni") },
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
private fun PaperLines(paper: Paper, color: Color, unit: Float, across: ScrollState, down: ScrollState) = Canvas(Modifier) {
    val step = LINE * unit
    fun lines(first: Float, scrolled: Int, end: Float) =
        (first - scrolled).let { at -> if (at < 0) at + ceil(-at / step) * step else at }.let { at -> generateSequence(at) { it + step }.takeWhile { it < end } }
    val rows = lines((MARGIN_TOP - 4) * unit + step, down.value, size.height)
    val columns = lines(step / 2, across.value, size.width)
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
 * Takes pen input before the text field and scrolling see it. A finger moves the page unless "Parmakla çiz" is on;
 * then one finger draws and two move it. With the hand, the pen moves it too.
 */
private fun Modifier.inkInput(
    state: PageState, pen: PenState, settings: Settings, wide: Boolean, across: ScrollState, down: ScrollState, unit: Float, glide: (Velocity) -> Unit,
) = pointerInput(state, unit, wide) {
    awaitPointerEventScope {
        var active: PointerId? = null
        var erasing = false
        // Fingers that may yet move the page or only tap it, and since when; then the page following them.
        var resting: Long? = null
        var moving = false
        var moved = Offset.Zero
        val speed = VelocityTracker()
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
        fun draws(c: PointerInputChange) = if (pen.tool == InkTool.HAND) false else c.isPen() || settings.fingerDraws && c.type == PointerType.Touch
        state.live.clear()
        while (true) {
            val event = awaitPointerEvent(PointerEventPass.Initial)
            val held = event.changes.filter { it.pressed && it.previousPressed && (it.isPen() || it.type == PointerType.Touch) }
            val touches = event.changes.filter { it.type == PointerType.Touch && it.pressed }
            val by = if (held.isEmpty()) Offset.Zero else held.fold(Offset.Zero) { sum, c -> sum + c.position - c.previousPosition } / held.size.toFloat()
            fun move(by: Offset) {
                across.dispatchRawDelta(-by.x)
                down.dispatchRawDelta(-by.y)
            }
            if (moving) {
                move(by)
                moved += by
                if (held.isNotEmpty()) speed.addPosition(event.changes.first().uptimeMillis, moved)
                event.changes.forEach { it.consume() }
                if (event.changes.none { it.pressed }) {
                    moving = false
                    val most = viewConfiguration.maximumFlingVelocity
                    glide(speed.calculateVelocity(Velocity(most, most)))
                }
                continue
            }
            fun startMoving() {
                moving = true
                resting = null
                moved = Offset.Zero
                speed.resetTracking()
            }
            resting?.let { since ->
                moved += by
                val now = event.changes.first().uptimeMillis
                when {
                    event.changes.none { it.pressed } -> resting = null
                    // Held still for long, it selects text instead.
                    now - since > viewConfiguration.longPressTimeoutMillis && event.changes.none { it.isPen() } && moved.getDistance() < viewConfiguration.touchSlop -> resting = null
                    moved.getDistance() > viewConfiguration.touchSlop -> {
                        move(moved)
                        startMoving()
                        event.changes.forEach { it.consume() }
                    }
                }
            }
            if (moving) continue
            val current = event.changes.find { it.id == active }
            if (current == null) {
                if (active != null) finish()
                val begun = event.changes.find { it.pressed && !it.previousPressed && !it.isConsumed } ?: continue
                if (!draws(begun)) {
                    // On a page of fixed width a finger is left to the scrolling around it, which also turns the days.
                    if (resting == null && (begun.isPen() || wide && begun.type == PointerType.Touch)) {
                        resting = begun.uptimeMillis
                        moved = Offset.Zero
                    }
                    continue
                }
                resting = null
                active = begun.id
                erasing = pen.tool == InkTool.ERASER || begun.type == PointerType.Eraser ||
                    begun.isPen() && (event.buttons.isPrimaryPressed || event.buttons.isSecondaryPressed) // barrel buttons
                put(begun)
            } else if (!current.pressed) {
                finish()
            } else if (!current.isPen() && touches.size >= 2) {
                state.live.clear()
                if (erasing) state.finishErase()
                active = null
                startMoving()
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
