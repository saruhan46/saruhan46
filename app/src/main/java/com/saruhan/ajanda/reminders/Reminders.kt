package com.saruhan.ajanda.reminders

import android.Manifest
import android.app.AlarmManager
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import androidx.core.app.NotificationCompat
import com.saruhan.ajanda.AjandaApp
import com.saruhan.ajanda.MainActivity
import com.saruhan.ajanda.R
import com.saruhan.ajanda.core.Status
import com.saruhan.ajanda.core.Task
import com.saruhan.ajanda.core.minuteLabel
import com.saruhan.ajanda.core.t
import kotlinx.coroutines.launch
import java.time.LocalDate
import java.time.LocalTime
import java.time.ZoneId

private const val CHANNEL = "reminders"

/** When to notify about [task] in epoch milliseconds, or null if it should not be scheduled. */
fun reminderTime(task: Task, now: Long, zone: ZoneId): Long? {
    val day = task.day ?: return null
    val minute = task.reminderMinute ?: return null
    if (task.status == Status.DONE) return null
    val at = LocalDate.ofEpochDay(day).atTime(LocalTime.of(minute / 60, minute % 60)).atZone(zone)
    return at.toInstant().toEpochMilli().takeIf { it > now }
}

class Reminders(private val context: Context) {
    private val alarms = context.getSystemService(AlarmManager::class.java)

    private fun intent(taskId: String): PendingIntent = PendingIntent.getBroadcast(
        context, 0,
        // The data URI is what makes each task's alarm distinct.
        Intent(context, ReminderReceiver::class.java).setData(Uri.parse("ajanda:task/$taskId")),
        PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
    )

    fun sync(taskId: String, task: Task?) {
        val pending = intent(taskId)
        val at = task?.let { reminderTime(it, System.currentTimeMillis(), ZoneId.systemDefault()) }
        when {
            at == null -> alarms.cancel(pending)
            Build.VERSION.SDK_INT < 31 || alarms.canScheduleExactAlarms() ->
                alarms.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pending)
            else -> alarms.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pending)
        }
    }

    fun notify(task: Task) {
        if (Build.VERSION.SDK_INT >= 33 &&
            context.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED
        ) return
        val manager = context.getSystemService(NotificationManager::class.java)
        manager.createNotificationChannel(
            NotificationChannel(CHANNEL, t("Hatırlatmalar"), NotificationManager.IMPORTANCE_HIGH),
        )
        val open = PendingIntent.getActivity(
            context, 0, Intent(context, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE,
        )
        val text = listOfNotNull(task.reminderMinute?.let(::minuteLabel), task.notes.ifBlank { null })
        manager.notify(
            task.id, 0,
            NotificationCompat.Builder(context, CHANNEL)
                .setSmallIcon(R.drawable.ic_notification)
                .setContentTitle(task.title)
                .setContentText(text.joinToString(" · "))
                .setContentIntent(open)
                .setAutoCancel(true)
                .setPriority(NotificationCompat.PRIORITY_HIGH)
                .build(),
        )
    }
}

class ReminderReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        val app = context.applicationContext as AjandaApp
        val taskId = intent.data?.lastPathSegmentOrSelf() ?: return
        val pending = goAsync()
        app.scope.launch {
            try {
                app.dao.task(taskId)?.takeIf { it.status != Status.DONE }?.let(app.reminders::notify)
            } finally {
                pending.finish()
            }
        }
    }

    private fun Uri.lastPathSegmentOrSelf() = schemeSpecificPart.substringAfterLast('/').ifEmpty { null }
}

/** Android drops alarms on restart, and clock changes make them wrong. */
class ResyncReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        val app = context.applicationContext as AjandaApp
        val pending = goAsync()
        app.scope.launch {
            try {
                app.dao.allTasks().forEach { app.reminders.sync(it.id, it) }
            } finally {
                pending.finish()
            }
        }
    }
}
