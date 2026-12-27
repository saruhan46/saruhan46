package com.saruhan.ajanda.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectDragGesturesAfterLongPress
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.absoluteOffset
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.TextAutoSize
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.KeyboardArrowLeft
import androidx.compose.material.icons.automirrored.rounded.KeyboardArrowRight
import androidx.compose.material.icons.rounded.Add
import androidx.compose.material3.Button
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.SegmentedButton
import androidx.compose.material3.SegmentedButtonDefaults
import androidx.compose.material3.SingleChoiceSegmentedButtonRow
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.AbsoluteAlignment
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.LayoutCoordinates
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.layout.positionInRoot
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextDecoration
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.max
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.saruhan.ajanda.core.Status
import com.saruhan.ajanda.core.Task
import com.saruhan.ajanda.core.label
import com.saruhan.ajanda.core.long
import com.saruhan.ajanda.core.monthGrid
import com.saruhan.ajanda.core.short
import com.saruhan.ajanda.core.t
import com.saruhan.ajanda.core.weekOf
import com.saruhan.ajanda.core.weekday
import com.saruhan.ajanda.data.Repository
import java.time.LocalDate
import java.time.YearMonth

private enum class PlanView(private val text: String) { WEEK("Hafta"), MONTH("Ay"), BOARD("Pano"); val label get() = t(text) }

@Composable
fun PlanScreen(repo: Repository, nav: Nav) {
    val tasks by repo.tasks.collectAsStateWithLifecycle(emptyList())
    var view by rememberSaveable { mutableStateOf(PlanView.WEEK) }
    var anchor by rememberSaveable { mutableStateOf(LocalDate.now()) }
    val today = LocalDate.now()
    val week = weekOf(anchor)
    val title = when (view) {
        PlanView.WEEK -> "${week.first().short()} – ${week.last().short()}"
        PlanView.MONTH -> YearMonth.from(anchor).label()
        PlanView.BOARD -> t("Pano")
    }
    fun step(by: Long) { anchor = if (view == PlanView.WEEK) anchor.plusWeeks(by) else anchor.plusMonths(by) }

    Column(Modifier.fillMaxSize()) {
        ScreenHeader(title) {
            if (view != PlanView.BOARD) {
                TextButton({ anchor = today }) { Text(t("Bugün")) }
                IconButton({ step(-1) }) { Icon(Icons.AutoMirrored.Rounded.KeyboardArrowLeft, t("Önceki")) }
                IconButton({ step(1) }) { Icon(Icons.AutoMirrored.Rounded.KeyboardArrowRight, t("Sonraki")) }
            }
            Button({ nav.editing = Task(title = "") }) {
                Icon(Icons.Rounded.Add, null)
                Text(t("Görev"), Modifier.padding(start = 6.dp))
            }
        }
        SingleChoiceSegmentedButtonRow(Modifier.padding(horizontal = 24.dp).width(320.dp)) {
            PlanView.entries.forEachIndexed { i, v ->
                SegmentedButton(
                    view == v, { view = v }, SegmentedButtonDefaults.itemShape(i, 3), icon = {},
                    colors = SegmentedButtonDefaults.colors(activeContainerColor = branchColor(0), activeContentColor = onBranch, inactiveContainerColor = Color.Transparent),
                ) { Text(v.label) }
            }
        }
        val body = Modifier.weight(1f).padding(start = 24.dp, end = 24.dp, top = 12.dp, bottom = 16.dp)
        when (view) {
            PlanView.WEEK -> WeekView(week, today, tasks, repo, nav, body)
            PlanView.MONTH -> MonthView(YearMonth.from(anchor), today, tasks, nav, body)
            PlanView.BOARD -> BoardView(tasks, repo, nav, body)
        }
    }
}

@Composable
private fun WeekView(week: List<LocalDate>, today: LocalDate, tasks: List<Task>, repo: Repository, nav: Nav, modifier: Modifier) {
    val scheme = MaterialTheme.colorScheme
    BoxWithConstraints(modifier) {
        val gap = 8.dp
        val column = max((maxWidth - gap * 6) / 7, 120.dp)
        val scroll = rememberScrollState()
        val step = with(LocalDensity.current) { (column + gap).roundToPx() }
        LaunchedEffect(week, step) { scroll.scrollTo(week.indexOf(today).coerceAtLeast(0) * step) }
        Row(Modifier.horizontalScroll(scroll).fillMaxHeight(), Arrangement.spacedBy(gap)) {
            week.forEach { day ->
                val mine = tasks.filter { it.day == day.toEpochDay() }.sortedBy { it.status == Status.DONE }
                Column(
                    Modifier.width(column).fillMaxHeight().glass(16.dp)
                        .then(if (day == today) Modifier.border(1.5.dp, accent(0), RoundedCornerShape(16.dp)) else Modifier),
                ) {
                    Row(
                        Modifier.fillMaxWidth().then(if (day == today) Modifier.background(Lit) else Modifier)
                            .clickable { nav.openDay(day) }.meter(mine).padding(start = 12.dp, end = 12.dp, top = 8.dp, bottom = 12.dp),
                        Arrangement.SpaceBetween, Alignment.CenterVertically,
                    ) {
                        val color = if (day == today) onBranch else scheme.onSurface
                        Text(day.weekday(), color = color, style = MaterialTheme.typography.labelLarge)
                        Text("${day.dayOfMonth}", color = color, style = MaterialTheme.typography.titleLarge)
                    }
                    LazyColumn(Modifier.weight(1f).padding(6.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                        items(mine, { it.id }) { TaskCard(it, false, Modifier.clickable { nav.editing = it }) }
                    }
                    IconButton({ nav.editing = Task(title = "", day = day.toEpochDay()) }, Modifier.align(Alignment.CenterHorizontally)) {
                        Icon(Icons.Rounded.Add, t("{0} için görev ekle", day.long()), tint = scheme.onSurfaceVariant)
                    }
                }
            }
        }
    }
}

/** A thin line filling up as the day's [tasks] get done. */
private fun Modifier.meter(tasks: List<Task>) = drawBehind {
    val y = size.height - 5.dp.toPx()
    val from = 12.dp.toPx()
    val to = size.width - from
    fun line(brush: Brush, end: Float) = drawLine(brush, Offset(from, y), Offset(end, y), 3.dp.toPx(), StrokeCap.Round)
    line(SolidColor(Color.Gray.copy(alpha = .35f)), to)
    val done = tasks.count { it.status == Status.DONE }
    if (done > 0) line(Brush.horizontalGradient(Sweep), from + (to - from) * done / tasks.size)
}

/** The more there is to do, the brighter the day. */
private fun Modifier.heat(open: Int): Modifier {
    val heat = open.coerceAtMost(5) / 5f
    val shape = RoundedCornerShape(12.dp)
    return clip(shape).background(Brush.linearGradient(listOf(neon(4).copy(alpha = .02f + .3f * heat), neon(2).copy(alpha = .05f + .2f * heat))))
        .border(1.dp, neon(2).copy(alpha = .22f + .6f * heat), shape)
}

@Composable
private fun TaskCard(task: Task, showDate: Boolean, modifier: Modifier = Modifier) {
    val scheme = MaterialTheme.colorScheme
    val done = task.status == Status.DONE
    Column(
        Modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp)).background(scheme.surfaceContainerLowest.copy(alpha = .7f))
            .taskLight(task, 12.dp, framed = true).then(modifier).padding(start = 15.dp, end = 10.dp, top = 10.dp, bottom = 10.dp),
    ) {
        Text(
            task.title, style = MaterialTheme.typography.bodyMedium, maxLines = 3, overflow = TextOverflow.Ellipsis,
            color = if (done) scheme.onSurfaceVariant else scheme.onSurface,
            textDecoration = if (done) TextDecoration.LineThrough else null,
        )
        TaskMeta(task, showDate)
    }
}

@Composable
private fun MonthView(month: YearMonth, today: LocalDate, tasks: List<Task>, nav: Nav, modifier: Modifier) {
    val scheme = MaterialTheme.colorScheme
    val byDay = tasks.filter { it.day != null }.groupBy { it.day }
    Column(modifier) {
        val weeks = monthGrid(month).chunked(7)
        Row(Modifier.padding(vertical = 8.dp)) {
            weeks.first().forEach {
                Text(
                    it.weekday(), Modifier.weight(1f).padding(start = 10.dp),
                    style = MaterialTheme.typography.labelLarge, color = scheme.onSurfaceVariant,
                )
            }
        }
        weeks.forEach { days ->
            Row(Modifier.weight(1f).padding(bottom = 6.dp), Arrangement.spacedBy(6.dp)) {
                days.forEach { day ->
                    MonthCell(
                        day, day == today, YearMonth.from(day) == month, byDay[day.toEpochDay()].orEmpty(),
                        Modifier.weight(1f).fillMaxHeight().heat(byDay[day.toEpochDay()].orEmpty().count { it.status != Status.DONE }).clickable { nav.openDay(day) },
                    )
                }
            }
        }
    }
}

@Composable
private fun MonthCell(day: LocalDate, isToday: Boolean, inMonth: Boolean, tasks: List<Task>, modifier: Modifier) {
    val scheme = MaterialTheme.colorScheme
    BoxWithConstraints(modifier.alpha(if (inMonth) 1f else .45f).semantics(mergeDescendants = true) { contentDescription = day.long() }) {
        val lines = ((maxHeight - 36.dp) / 20.dp).toInt().coerceAtLeast(0)
        val shown = if (tasks.size > lines) tasks.take((lines - 1).coerceAtLeast(0)) else tasks
        Column(Modifier.padding(4.dp)) {
            Box((if (isToday) Modifier.glow(neon(0), 14.dp, 6.dp).size(28.dp).background(Lit, CircleShape) else Modifier.size(28.dp)), Alignment.Center) {
                Text(
                    "${day.dayOfMonth}", color = if (isToday) onBranch else scheme.onSurface,
                    style = MaterialTheme.typography.labelLarge,
                )
            }
            shown.forEach {
                Text(
                    it.title, Modifier.fillMaxWidth().padding(bottom = 2.dp).clip(MaterialTheme.shapes.extraSmall)
                        .background(neon(glowOf(it)).copy(alpha = .22f)).drawBehind { drawRect(neon(glowOf(it)), size = Size(2.dp.toPx(), size.height)) }
                        .padding(start = 6.dp, end = 4.dp),
                    style = MaterialTheme.typography.labelSmall, maxLines = 1, overflow = TextOverflow.Ellipsis,
                    textDecoration = if (it.status == Status.DONE) TextDecoration.LineThrough else null,
                )
            }
            if (shown.size < tasks.size) Text(
                "+${tasks.size - shown.size}", Modifier.padding(start = 4.dp),
                style = MaterialTheme.typography.labelSmall, color = scheme.onSurfaceVariant,
            )
        }
    }
}

@Composable
private fun BoardView(tasks: List<Task>, repo: Repository, nav: Nav, modifier: Modifier) {
    val scheme = MaterialTheme.colorScheme
    var dragged by remember { mutableStateOf<Task?>(null) }
    var finger by remember { mutableStateOf(Offset.Zero) }
    var board by remember { mutableStateOf<LayoutCoordinates?>(null) }
    val rtl = LocalLayoutDirection.current == LayoutDirection.Rtl
    BoxWithConstraints(modifier.onGloballyPositioned { board = it }) {
        val columnPx = constraints.maxWidth / 3f
        fun target() = (finger.x / columnPx).toInt().coerceIn(0, 2).let { Status.entries[if (rtl) 2 - it else it] }
        val drop by rememberUpdatedState {
            dragged?.let { if (it.status != target()) repo.save(it.copy(status = target())) }
            dragged = null
        }
        Row(Modifier.fillMaxSize(), Arrangement.spacedBy(12.dp)) {
            Status.entries.forEach { status ->
                val mine = tasks.filter { it.status == status }
                val aimed = dragged != null && target() == status
                Column(
                    Modifier.weight(1f).fillMaxHeight().glass()
                        .then(if (aimed) Modifier.background(neon(glowOf(status)).copy(alpha = .16f)).border(2.dp, accent(glowOf(status)), RoundedCornerShape(20.dp)) else Modifier),
                ) {
                    val color = glowOf(status)
                    Row(
                        Modifier.padding(8.dp).glow(neon(color), 20.dp, 7.dp).fillMaxWidth()
                            .background(Brush.linearGradient(listOf(branchColor(color), branchEnd(color))), CircleShape).padding(12.dp, 8.dp),
                        Arrangement.spacedBy(4.dp), Alignment.CenterVertically,
                    ) {
                        Text(
                            status.label, Modifier.weight(1f), style = MaterialTheme.typography.titleMedium, color = onBranch,
                            autoSize = TextAutoSize.StepBased(10.sp, MaterialTheme.typography.titleMedium.fontSize),
                            maxLines = 1, overflow = TextOverflow.Ellipsis,
                        )
                        Text("${mine.size}", style = MaterialTheme.typography.titleMedium, color = onBranch)
                    }
                    LazyColumn(Modifier.weight(1f).padding(horizontal = 8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        items(mine, { it.id }) { task ->
                            var card by remember { mutableStateOf<LayoutCoordinates?>(null) }
                            val current by rememberUpdatedState(task)
                            TaskCard(
                                task, true,
                                Modifier.onGloballyPositioned { card = it }
                                    .alpha(if (dragged?.id == task.id) .35f else 1f)
                                    .clickable { nav.editing = task }
                                    .pointerInput(task.id) {
                                        detectDragGesturesAfterLongPress(
                                            onDragStart = { at ->
                                                val from = card?.positionInRoot() ?: Offset.Zero
                                                finger = from + at - (board?.positionInRoot() ?: Offset.Zero)
                                                dragged = current
                                            },
                                            onDragEnd = { drop() },
                                            onDragCancel = { dragged = null },
                                        ) { change, amount -> change.consume(); finger += amount }
                                    },
                            )
                        }
                    }
                    TextButton({ nav.editing = Task(title = "", status = status) }, Modifier.fillMaxWidth()) {
                        Icon(Icons.Rounded.Add, null)
                        Text(t("Görev ekle"))
                    }
                }
            }
        }
        dragged?.let { task ->
            val width = with(LocalDensity.current) { (columnPx * .85f).toDp() }
            Box(
                Modifier.align(AbsoluteAlignment.TopLeft).absoluteOffset { IntOffset((finger.x - columnPx * .4f).toInt(), (finger.y - 24.dp.toPx()).toInt()) }
                    .width(width).shadow(12.dp, MaterialTheme.shapes.small),
            ) { TaskCard(task, true) }
        }
    }
}
