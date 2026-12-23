package com.saruhan.ajanda.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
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
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.saruhan.ajanda.core.Page
import com.saruhan.ajanda.core.Status
import com.saruhan.ajanda.core.Task
import com.saruhan.ajanda.core.long
import com.saruhan.ajanda.data.Repository
import kotlinx.coroutines.launch
import java.time.LocalDate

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
            today -> "Bugün"
            today.plusDays(1) -> "Yarın"
            today.minusDays(1) -> "Dün"
            else -> null
        }
        ScreenHeader(if (shown.year == today.year) shown.long() else "${shown.long()} ${shown.year}") {
            if (label != null) Text(label, color = MaterialTheme.colorScheme.tertiary, style = MaterialTheme.typography.titleMedium)
            if (shown != today) TextButton({ go((today.toEpochDay() - FIRST_DAY).toInt()) }) { Text("Bugüne dön") }
            IconButton({ go(pager.currentPage - 1) }) { Icon(Icons.AutoMirrored.Rounded.KeyboardArrowLeft, "Önceki gün") }
            IconButton({ go(pager.currentPage + 1) }) { Icon(Icons.AutoMirrored.Rounded.KeyboardArrowRight, "Sonraki gün") }
        }
        HorizontalPager(pager, Modifier.weight(1f)) { index ->
            val day = index + FIRST_DAY
            BoxWithConstraints(Modifier.fillMaxSize().padding(start = 16.dp, end = 16.dp, bottom = 16.dp)) {
                val list = @Composable { m: Modifier -> DayTasks(day, today.toEpochDay(), tasks, repo, nav, m) }
                val note = @Composable { m: Modifier ->
                    Box(m) { rememberPageState(Page.journal(day), repo)?.let { PageEditor(it, pen, settings) } }
                }
                val listWidth = (maxWidth * .36f).coerceAtMost(420.dp)
                if (maxWidth > maxHeight) Row(Modifier.fillMaxSize(), Arrangement.spacedBy(16.dp)) {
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
private fun DayTasks(day: Long, today: Long, tasks: List<Task>, repo: Repository, nav: Nav, modifier: Modifier) {
    val scheme = MaterialTheme.colorScheme
    val mine = tasks.filter { it.day == day }.sortedBy { it.status == Status.DONE }
    val late = if (day == today) tasks.filter { it.day != null && it.day < day && it.status != Status.DONE } else emptyList()
    Column(modifier.clip(MaterialTheme.shapes.medium).background(scheme.surfaceContainerLow)) {
        LazyColumn(Modifier.weight(1f).padding(horizontal = 4.dp)) {
            if (late.isNotEmpty()) {
                item { ListTitle("Geciken", scheme.tertiary) }
                items(late, { it.id }) { TaskRow(it, true, { repo.save(it.toggled()) }, { nav.editing = it }) }
            }
            item {
                val left = mine.count { it.status != Status.DONE }
                ListTitle(
                    when {
                        mine.isEmpty() -> "Bu güne görev yok"
                        left == 0 -> "Hepsi bitti"
                        else -> "$left görev kaldı"
                    },
                    scheme.onSurfaceVariant,
                )
            }
            items(mine, { it.id }) { TaskRow(it, false, { repo.save(it.toggled()) }, { nav.editing = it }) }
        }
        QuickAdd { repo.save(Task(title = it, day = day)) }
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
        text, { text = it }, Modifier.fillMaxWidth(), singleLine = true,
        placeholder = { Text("Görev ekle") },
        trailingIcon = { IconButton(submit, enabled = text.isNotBlank()) { Icon(Icons.Rounded.Add, "Görevi ekle") } },
        keyboardOptions = KeyboardOptions(KeyboardCapitalization.Sentences, imeAction = ImeAction.Done),
        keyboardActions = KeyboardActions { submit() },
        colors = TextFieldDefaults.colors(
            unfocusedIndicatorColor = Color.Transparent,
            unfocusedContainerColor = MaterialTheme.colorScheme.surfaceContainerHighest,
            focusedContainerColor = MaterialTheme.colorScheme.surfaceContainerHighest,
        ),
    )
}
