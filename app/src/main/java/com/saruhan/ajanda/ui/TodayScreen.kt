package com.saruhan.ajanda.ui

import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.pager.HorizontalPager
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.KeyboardArrowLeft
import androidx.compose.material.icons.automirrored.rounded.KeyboardArrowRight
import androidx.compose.material.icons.rounded.Add
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TextField
import androidx.compose.material3.TextFieldDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.saruhan.ajanda.core.Page
import com.saruhan.ajanda.core.Status
import com.saruhan.ajanda.core.Task
import com.saruhan.ajanda.core.long
import com.saruhan.ajanda.core.longWithYear
import com.saruhan.ajanda.core.t
import com.saruhan.ajanda.core.weekday
import com.saruhan.ajanda.data.Repository
import java.time.LocalDate
import kotlinx.coroutines.launch

/** About 270 years of days, starting at the epoch minus 100 years. */
private const val DAYS = 100_000
private const val FIRST_DAY = -36_500L

@Composable
fun TodayScreen(repo: Repository, settings: Settings, nav: Nav, pen: PenState) {
    val tasks by repo.tasks.collectAsStateWithLifecycle(emptyList())
    val today = LocalDate.now()
    val pager = rememberPagerState((nav.day.toEpochDay() - FIRST_DAY).toInt()) { DAYS }
    val scope = rememberCoroutineScope()
    fun go(to: Int) = scope.launch { pager.animateScrollToPage(to) }

    LaunchedEffect(pager) {
        snapshotFlow { pager.settledPage }.collect { nav.day = LocalDate.ofEpochDay(it + FIRST_DAY) }
    }

    Column(Modifier.fillMaxSize()) {
        val shown = LocalDate.ofEpochDay(pager.currentPage + FIRST_DAY)
        val label = when (shown) {
            today -> t("Bugün")
            today.plusDays(1) -> t("Yarın")
            today.minusDays(1) -> t("Dün")
            else -> null
        }
        ScreenHeader(if (shown.year == today.year) shown.long() else shown.longWithYear()) {
            if (label != null) Text(label, modifier = Modifier.border(1.dp, accent(0), CircleShape).padding(14.dp, 5.dp), color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.titleMedium)
            if (shown != today) TextButton({ go((today.toEpochDay() - FIRST_DAY).toInt()) }) { Text(t("Bugüne dön")) }
            IconButton({ go(pager.currentPage - 1) }) { Icon(Icons.AutoMirrored.Rounded.KeyboardArrowLeft, t("Önceki gün")) }
            IconButton({ go(pager.currentPage + 1) }) { Icon(Icons.AutoMirrored.Rounded.KeyboardArrowRight, t("Sonraki gün")) }
        }
        HorizontalPager(pager, Modifier.weight(1f)) { index ->
            val day = index + FIRST_DAY
            BoxWithConstraints(Modifier.fillMaxSize().padding(start = 16.dp, end = 16.dp, bottom = 16.dp)) {
                // Stacked, as in portrait, the tasks get a low panel with the ring beside the list rather than above it.
                val stacked = maxWidth <= maxHeight
                val ringWidth = if (!stacked) null else if (maxWidth > 560.dp) 170.dp else 116.dp
                val list = @Composable { m: Modifier -> DayTasks(day, today.toEpochDay(), tasks, repo, nav, ringWidth, m) }
                val note = @Composable { m: Modifier ->
                    Box(m) { rememberPageState(Page.journal(day).id)?.let { PageEditor(it, pen, settings) } }
                }
                val listWidth = (maxWidth * .36f).coerceAtMost(420.dp)
                if (!stacked) Row(Modifier.fillMaxSize(), Arrangement.spacedBy(16.dp)) {
                    list(Modifier.width(listWidth).fillMaxHeight())
                    note(Modifier.weight(1f).fillMaxHeight())
                } else Column(Modifier.fillMaxSize(), Arrangement.spacedBy(8.dp)) {
                    list(Modifier.weight(.36f).fillMaxWidth())
                    note(Modifier.weight(.64f).fillMaxWidth())
                }
            }
        }
    }
}

@Composable
private fun DayTasks(day: Long, today: Long, tasks: List<Task>, repo: Repository, nav: Nav, ringWidth: Dp?, modifier: Modifier) {
    val scheme = MaterialTheme.colorScheme
    val mine = tasks.filter { it.day == day }.sortedBy { it.status == Status.DONE }
    val late = if (day == today) tasks.filter { it.day != null && it.day < day && it.status != Status.DONE } else emptyList()
    val date = LocalDate.ofEpochDay(day)
    Row(modifier.glass()) {
        if (ringWidth != null) DayHud(date, mine, true, Modifier.width(ringWidth).align(Alignment.CenterVertically))
        Column(Modifier.weight(1f)) {
            LazyColumn(
                Modifier.weight(1f).padding(horizontal = 10.dp),
                contentPadding = PaddingValues(top = 8.dp), verticalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                if (ringWidth == null) item { DayHud(date, mine, false) }
                if (late.isNotEmpty()) {
                    item { ListTitle(t("Geciken"), scheme.tertiary) }
                    items(late, { it.id }) { TaskRow(it, true, { repo.save(it.toggled()) }, { nav.editing = it }) }
                }
                if (late.isNotEmpty() && mine.isNotEmpty()) item { ListTitle(t("Bugünün görevleri"), scheme.onSurfaceVariant) }
                items(mine, { it.id }) { TaskRow(it, false, { repo.save(it.toggled()) }, { nav.editing = it }) }
            }
            QuickAdd { repo.save(Task(title = it, day = day)) }
        }
    }
}

/** The day's number inside a ring that fills as its tasks get done; [stacked] has the words below it. */
@Composable
private fun DayHud(day: LocalDate, tasks: List<Task>, stacked: Boolean, modifier: Modifier = Modifier) {
    val scheme = MaterialTheme.colorScheme
    val type = MaterialTheme.typography
    val done = tasks.count { it.status == Status.DONE }
    val ring = @Composable {
        Hud(if (tasks.isEmpty()) 0f else done.toFloat() / tasks.size, if (stacked) 92.dp else 108.dp) {
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                Text("${day.dayOfMonth}", style = type.headlineLarge)
                Text(day.weekday(), style = type.labelMedium, color = scheme.onSurfaceVariant)
            }
        }
    }
    val words = @Composable {
        val align = if (stacked) TextAlign.Center else TextAlign.Start
        Text(
            when {
                tasks.isEmpty() -> t("Bu güne görev yok")
                done == tasks.size -> t("Hepsi bitti")
                else -> t("{0} görev kaldı", tasks.size - done)
            },
            style = if (stacked) type.titleMedium else type.titleLarge, textAlign = align,
        )
        if (tasks.isNotEmpty()) Text(
            t("%{0} tamamlandı", 100 * done / tasks.size), color = scheme.onSurfaceVariant, style = type.bodyMedium, textAlign = align,
        )
    }
    if (stacked) Column(modifier.padding(start = 10.dp), Arrangement.spacedBy(4.dp), Alignment.CenterHorizontally) {
        ring()
        words()
    } else Row(modifier.fillMaxWidth().padding(start = 6.dp, top = 6.dp, bottom = 6.dp), Arrangement.spacedBy(16.dp), Alignment.CenterVertically) {
        ring()
        Column { words() }
    }
}

@Composable
private fun ListTitle(text: String, color: Color) =
    Text(text, Modifier.padding(start = 12.dp, top = 14.dp, bottom = 4.dp), color, style = MaterialTheme.typography.titleMedium)

@Composable
private fun QuickAdd(onAdd: (String) -> Unit) {
    var text by remember { mutableStateOf("") }
    val submit = { if (text.isNotBlank()) { onAdd(text.trim()); text = "" } }
    TextField(
        text, { text = it },
        Modifier.fillMaxWidth().padding(10.dp).border(1.dp, Brush.linearGradient(Sweep.map { it.copy(alpha = .5f) }), RoundedCornerShape(16.dp)),
        shape = RoundedCornerShape(16.dp), singleLine = true,
        placeholder = { Text(t("Görev ekle")) },
        trailingIcon = { IconButton(submit, enabled = text.isNotBlank()) { Icon(Icons.Rounded.Add, t("Görevi ekle")) } },
        keyboardOptions = KeyboardOptions(KeyboardCapitalization.Sentences, imeAction = ImeAction.Done),
        keyboardActions = KeyboardActions { submit() },
        colors = TextFieldDefaults.colors(
            unfocusedIndicatorColor = Color.Transparent, focusedIndicatorColor = Color.Transparent,
            unfocusedContainerColor = MaterialTheme.colorScheme.surfaceContainerLowest.copy(alpha = .6f),
            focusedContainerColor = MaterialTheme.colorScheme.surfaceContainerLowest,
        ),
    )
}
