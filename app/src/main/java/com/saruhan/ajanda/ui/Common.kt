package com.saruhan.ajanda.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.text.TextAutoSize
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.Check
import androidx.compose.material.icons.rounded.Flag
import androidx.compose.material.icons.rounded.NotificationsNone
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.layout.Layout
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextRange
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextDecoration
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.saruhan.ajanda.core.Priority
import com.saruhan.ajanda.core.Status
import com.saruhan.ajanda.core.Task
import com.saruhan.ajanda.core.minuteLabel
import com.saruhan.ajanda.core.short
import com.saruhan.ajanda.core.t
import java.time.LocalDate

@Composable
fun ScreenHeader(title: String, modifier: Modifier = Modifier, actions: @Composable RowScope.() -> Unit = {}) {
    Column(modifier.fillMaxWidth().padding(start = 24.dp, end = 16.dp, top = 14.dp, bottom = 12.dp)) {
        Layout({
            Text(
                title, style = MaterialTheme.typography.headlineMedium,
                maxLines = 1, overflow = TextOverflow.Ellipsis,
                autoSize = TextAutoSize.StepBased(16.sp, MaterialTheme.typography.headlineMedium.fontSize),
            )
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically, content = actions)
        }, Modifier.padding(bottom = 8.dp)) { (name, buttons), limits ->
            // On a phone the buttons go below a title they would leave no room for.
            val loose = limits.copy(minWidth = 0, minHeight = 0)
            val right = buttons.measure(loose)
            val gap = if (right.width > 0) 8.dp.roundToPx() else 0
            val beside = limits.maxWidth - right.width - gap
            val stacked = beside < 150.dp.roundToPx()
            val left = name.measure(loose.copy(maxWidth = if (stacked) limits.maxWidth else beside))
            val height = if (stacked) left.height + right.height else maxOf(left.height, right.height)
            layout(limits.maxWidth, height) {
                left.placeRelative(0, if (stacked) 0 else (height - left.height) / 2)
                right.placeRelative(limits.maxWidth - right.width, if (stacked) left.height else (height - right.height) / 2)
            }
        }
        LightLine()
    }
}

@Composable
fun EmptyState(title: String, hint: String, modifier: Modifier = Modifier) {
    Column(modifier.padding(32.dp), Arrangement.Center, Alignment.CenterHorizontally) {
        Text(title, style = MaterialTheme.typography.titleLarge, textAlign = TextAlign.Center)
        Spacer(Modifier.height(6.dp))
        Text(hint, color = MaterialTheme.colorScheme.onSurfaceVariant, textAlign = TextAlign.Center)
    }
}

@Composable
fun ToolButton(icon: ImageVector, label: String, enabled: Boolean = true, selected: Boolean = false, onClick: () -> Unit) {
    val scheme = MaterialTheme.colorScheme
    IconButton(
        onClick, enabled = enabled,
        modifier = if (selected) Modifier.clip(CircleShape).background(scheme.primaryContainer) else Modifier,
    ) { Icon(icon, label) }
}

@Composable
fun ColorDot(color: Color, label: String, selected: Boolean, onClick: () -> Unit) {
    Box(
        Modifier.size(36.dp).clip(CircleShape).clickable(role = Role.RadioButton, onClick = onClick)
            .semantics { contentDescription = label },
        Alignment.Center,
    ) {
        if (selected) Box(Modifier.size(30.dp).border(2.dp, MaterialTheme.colorScheme.onSurface, CircleShape))
        Box(Modifier.size(20.dp).background(color, CircleShape))
    }
}

@Composable
fun NameDialog(title: String, initial: String = "", confirm: String = t("Kaydet"), onDismiss: () -> Unit, onName: (String) -> Unit) {
    var value by remember { mutableStateOf(TextFieldValue(initial, TextRange(0, initial.length))) }
    val focus = remember { FocusRequester() }
    val submit = { if (value.text.isNotBlank()) { onName(value.text.trim()); onDismiss() } }
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(title) },
        text = {
            OutlinedTextField(
                value, { value = it }, Modifier.fillMaxWidth().focusRequester(focus), singleLine = true,
                label = { Text(t("Ad")) },
                keyboardOptions = KeyboardOptions(KeyboardCapitalization.Sentences, imeAction = ImeAction.Done),
                keyboardActions = KeyboardActions { submit() },
            )
        },
        confirmButton = { TextButton(submit, enabled = value.text.isNotBlank()) { Text(confirm) } },
        dismissButton = { TextButton(onDismiss) { Text(t("Vazgeç")) } },
    )
    LaunchedEffect(Unit) { focus.requestFocus() }
}

@Composable
fun ConfirmDialog(title: String, text: String, confirm: String, onDismiss: () -> Unit, onConfirm: () -> Unit) {
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(title) },
        text = { Text(text) },
        confirmButton = {
            TextButton({ onConfirm(); onDismiss() }) { Text(confirm, color = MaterialTheme.colorScheme.error) }
        },
        dismissButton = { TextButton(onDismiss) { Text(t("Vazgeç")) } },
    )
}

@Composable
fun DoneCircle(done: Boolean, color: Int, onToggle: () -> Unit) {
    Box(
        Modifier.size(44.dp).clip(CircleShape).clickable(role = Role.Checkbox, onClick = onToggle)
            .semantics { contentDescription = if (done) t("Bitti işaretini kaldır") else t("Bitti olarak işaretle") },
        Alignment.Center,
    ) {
        if (done) {
            Box(Modifier.glow(neon(color), 11.dp, 5.dp).size(22.dp).background(branchColor(color), CircleShape), Alignment.Center) {
                Icon(Icons.Rounded.Check, null, Modifier.size(16.dp), tint = onBranch)
            }
        } else {
            Box(Modifier.size(22.dp).border(2.dp, accent(color), CircleShape))
        }
    }
}

fun Task.toggled() = copy(status = if (status == Status.DONE) Status.TODO else Status.DONE)

@Composable
fun TaskRow(task: Task, showDate: Boolean, onToggle: () -> Unit, onOpen: () -> Unit, modifier: Modifier = Modifier) {
    val scheme = MaterialTheme.colorScheme
    val done = task.status == Status.DONE
    Row(
        modifier.fillMaxWidth().taskLight(task, 14.dp, framed = false).clickable(onClick = onOpen).padding(start = 6.dp, end = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        DoneCircle(done, glowOf(task), onToggle)
        Column(Modifier.weight(1f).padding(vertical = 8.dp)) {
            Text(
                task.title, maxLines = 2, overflow = TextOverflow.Ellipsis,
                color = if (done) scheme.onSurfaceVariant else scheme.onSurface,
                textDecoration = if (done) TextDecoration.LineThrough else null,
            )
            TaskMeta(task, showDate)
        }
    }
}

@Composable
fun TaskMeta(task: Task, showDate: Boolean) {
    val scheme = MaterialTheme.colorScheme
    val day = task.day?.let(LocalDate::ofEpochDay)
    val late = day != null && day < LocalDate.now() && task.status != Status.DONE
    val hasDate = showDate && day != null
    if (!hasDate && task.reminderMinute == null && task.priority != Priority.HIGH) return
    FlowRow(Modifier.padding(top = 2.dp), Arrangement.spacedBy(8.dp), itemVerticalAlignment = Alignment.CenterVertically) {
        if (task.priority == Priority.HIGH) {
            Icon(Icons.Rounded.Flag, t("Yüksek öncelik"), Modifier.size(16.dp), tint = scheme.tertiary)
        }
        if (hasDate) Text(
            day!!.short(), style = MaterialTheme.typography.labelMedium,
            color = if (late) scheme.tertiary else scheme.onSurfaceVariant,
        )
        task.reminderMinute?.let {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Icon(Icons.Rounded.NotificationsNone, null, Modifier.size(16.dp), tint = scheme.onSurfaceVariant)
                Text(minuteLabel(it), style = MaterialTheme.typography.labelMedium, color = scheme.onSurfaceVariant)
            }
        }
    }
}
