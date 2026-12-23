package com.saruhan.ajanda.reminders

import android.app.AlarmManager
import android.content.Context
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.saruhan.ajanda.core.Status
import com.saruhan.ajanda.core.Task
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Shadows.shadowOf
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId

@RunWith(AndroidJUnit4::class)
class RemindersTest {
    private val zone = ZoneId.of("Europe/Istanbul")
    private val now = Instant.parse("2026-12-23T09:00:00Z").toEpochMilli() // 12:00 local
    private val task = Task(title = "t", day = LocalDate.of(2026, 12, 23).toEpochDay(), reminderMinute = 13 * 60)

    @Test fun `only future, dated, unfinished tasks are scheduled`() {
        assertEquals(now + 3_600_000, reminderTime(task, now, zone))
        assertNull(reminderTime(task.copy(reminderMinute = 11 * 60), now, zone))
        assertNull(reminderTime(task.copy(status = Status.DONE), now, zone))
        assertNull(reminderTime(task.copy(day = null), now, zone))
        assertNull(reminderTime(task.copy(reminderMinute = null), now, zone))
    }

    @Test fun `each task has its own alarm, and finishing cancels it`() {
        val context = ApplicationProvider.getApplicationContext<Context>()
        val alarms = shadowOf(context.getSystemService(AlarmManager::class.java))
        val reminders = Reminders(context)
        val a = task.copy(id = "a", day = LocalDate.now().plusDays(2).toEpochDay()); val b = a.copy(id = "b")
        reminders.sync("a", a); reminders.sync("b", b)
        assertEquals(2, alarms.scheduledAlarms.size)
        reminders.sync("a", a.copy(status = Status.DONE))
        assertEquals(1, alarms.scheduledAlarms.size)
    }
}
