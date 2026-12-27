package com.saruhan.ajanda.ui

import android.Manifest
import android.content.pm.PackageManager
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.Close
import androidx.compose.material.icons.rounded.Delete
import androidx.compose.material.icons.rounded.Event
import androidx.compose.material.icons.rounded.Hub
import androidx.compose.material.icons.rounded.Notifications
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.DatePicker
import androidx.compose.material3.DatePickerDialog
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.SegmentedButton
import androidx.compose.material3.SegmentedButtonDefaults
import androidx.compose.material3.SingleChoiceSegmentedButtonRow
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TimePicker
import androidx.compose.material3.rememberDatePickerState
import androidx.compose.material3.rememberTimePickerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.saruhan.ajanda.core.Priority
import com.saruhan.ajanda.core.Status
import com.saruhan.ajanda.core.Task
import com.saruhan.ajanda.core.long
import com.saruhan.ajanda.core.minuteLabel
import com.saruhan.ajanda.core.t
import com.saruhan.ajanda.data.Repository
import com.saruhan.ajanda.reminders.reminderTime
import java.time.LocalDate
import java.time.LocalTime
import java.time.ZoneId

private const val DAY_MS = 86_400_000L

@Composable
fun TaskDialog(initial: Task, repo: Repository, nav: Nav) {
    var task by remember { mutableStateOf(initial) }
    var picking by remember { mutableStateOf<String?>(null) }
    val tasks by repo.tasks.collectAsStateWithLifecycle(emptyList())
    val nodes by repo.nodes.collectAsStateWithLifecycle(emptyList())
    val exists = tasks.any { it.id == initial.id }
    val node = nodes.find { it.taskId == initial.id }
    val context = LocalContext.current
    fun allowed() = Build.VERSION.SDK_INT < 33 ||
        context.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED
    var canNotify by remember { mutableStateOf(allowed()) }
    val askPermission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { canNotify = it }
    val close = { nav.editing = null }

    AlertDialog(
        onDismissRequest = close,
        title = {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(if (exists) t("Görev") else t("Yeni görev"), Modifier.weight(1f))
                if (node != null) IconButton({ close(); nav.openMap(node.mapId, node.id) }) {
                    Icon(Icons.Rounded.Hub, t("Haritada göster"))
                }
                if (exists) IconButton({ repo.deleteTask(task.id); close() }) { Icon(Icons.Rounded.Delete, t("Görevi sil")) }
            }
        },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState()), Arrangement.spacedBy(12.dp)) {
                OutlinedTextField(
                    task.title, { task = task.copy(title = it) }, Modifier.fillMaxWidth(), label = { Text(t("Ne yapılacak?")) },
                    keyboardOptions = KeyboardOptions(KeyboardCapitalization.Sentences),
                )
                OutlinedTextField(
                    task.notes, { task = task.copy(notes = it) }, Modifier.fillMaxWidth(), label = { Text(t("Açıklama")) }, minLines = 2,
                    keyboardOptions = KeyboardOptions(KeyboardCapitalization.Sentences),
                )
                PickRow(
                    Icons.Rounded.Event, task.day?.let { LocalDate.ofEpochDay(it).long() } ?: t("Tarih ekle"), t("Tarihi kaldır"),
                    task.day != null, { task = task.copy(day = null, reminderMinute = null) },
                ) { picking = "day" }
                PickRow(
                    Icons.Rounded.Notifications, task.reminderMinute?.let { t("{0} hatırlat", minuteLabel(it)) } ?: t("Hatırlatma ekle"),
                    t("Hatırlatmayı kaldır"), task.reminderMinute != null, { task = task.copy(reminderMinute = null) },
                ) { picking = "time" }
                val warning = when {
                    task.reminderMinute == null || task.status == Status.DONE -> null
                    !canNotify -> t("Bildirim izni kapalı. Hatırlatma için Ayarlar > Uygulamalar > Ajanda'dan açın.")
                    reminderTime(task, System.currentTimeMillis(), ZoneId.systemDefault()) == null ->
                        t("Bu saat geçti, hatırlatma gelmeyecek.")
                    else -> null
                }
                if (warning != null) Text(
                    warning, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall,
                )
                Choice(t("Öncelik"), Priority.entries, task.priority, { it.label }) { task = task.copy(priority = it) }
                Choice(t("Durum"), Status.entries, task.status, { it.label }) { task = task.copy(status = it) }
            }
        },
        confirmButton = {
            TextButton({ repo.save(task.copy(title = task.title.trim())); close() }, enabled = task.title.isNotBlank()) {
                Text(t("Kaydet"))
            }
        },
        dismissButton = { TextButton(close) { Text(t("Vazgeç")) } },
    )

    when (picking) {
        "day" -> DayPicker(task.day, { picking = null }) { task = task.copy(day = it) }
        "time" -> TimePickerDialog(task.reminderMinute, { picking = null }) {
            task = task.copy(reminderMinute = it, day = task.day ?: LocalDate.now().toEpochDay())
            if (!canNotify && Build.VERSION.SDK_INT >= 33) askPermission.launch(Manifest.permission.POST_NOTIFICATIONS)
        }
    }
}

@Composable
private fun PickRow(
    icon: ImageVector, label: String, clearLabel: String, canClear: Boolean, onClear: () -> Unit, onPick: () -> Unit,
) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        TextButton(onPick, Modifier.weight(1f)) {
            Icon(icon, null)
            Text(label, Modifier.weight(1f).padding(start = 12.dp))
        }
        if (canClear) IconButton(onClear) { Icon(Icons.Rounded.Close, clearLabel) }
    }
}

@Composable
fun <T> Choice(label: String, items: List<T>, selected: T, name: (T) -> String, onPick: (T) -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text(label, style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
        SingleChoiceSegmentedButtonRow(Modifier.fillMaxWidth()) {
            items.forEachIndexed { i, item ->
                SegmentedButton(
                    item == selected, { onPick(item) }, SegmentedButtonDefaults.itemShape(i, items.size), icon = {},
                ) { Text(name(item), maxLines = 1) }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun DayPicker(day: Long?, onDismiss: () -> Unit, onPick: (Long) -> Unit) {
    val state = rememberDatePickerState((day ?: LocalDate.now().toEpochDay()) * DAY_MS)
    DatePickerDialog(
        onDismiss,
        { TextButton({ state.selectedDateMillis?.let { onPick(Math.floorDiv(it, DAY_MS)) }; onDismiss() }) { Text(t("Seç")) } },
        dismissButton = { TextButton(onDismiss) { Text(t("Vazgeç")) } },
    ) { DatePicker(state) }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun TimePickerDialog(minute: Int?, onDismiss: () -> Unit, onPick: (Int) -> Unit) {
    val start = minute ?: ((LocalTime.now().hour + 1) % 24 * 60)
    val state = rememberTimePickerState(start / 60, start % 60, is24Hour = true)
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(t("Hatırlatma saati")) },
        text = { TimePicker(state) },
        confirmButton = { TextButton({ onPick(state.hour * 60 + state.minute); onDismiss() }) { Text(t("Seç")) } },
        dismissButton = { TextButton(onDismiss) { Text(t("Vazgeç")) } },
    )
}
