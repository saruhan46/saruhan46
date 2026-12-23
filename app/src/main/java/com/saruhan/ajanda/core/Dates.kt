package com.saruhan.ajanda.core

import java.time.DayOfWeek
import java.time.LocalDate
import java.time.YearMonth
import java.time.format.DateTimeFormatter
import java.time.temporal.TemporalAdjusters
import java.util.Locale

val TR: Locale = Locale.forLanguageTag("tr-TR")

private val longFormat = DateTimeFormatter.ofPattern("d MMMM EEEE", TR)
private val shortFormat = DateTimeFormatter.ofPattern("d MMM", TR)
private val monthFormat = DateTimeFormatter.ofPattern("LLLL yyyy", TR)
private val weekdayFormat = DateTimeFormatter.ofPattern("EEE", TR)

fun LocalDate.long(): String = format(longFormat)
fun LocalDate.short(): String = format(shortFormat)
fun LocalDate.weekday(): String = format(weekdayFormat)
fun YearMonth.label(): String = format(monthFormat).replaceFirstChar { it.titlecase(TR) }

fun minuteLabel(minute: Int): String = "%02d:%02d".format(Locale.ROOT, minute / 60, minute % 60)

fun weekOf(day: LocalDate): List<LocalDate> {
    val monday = day.with(TemporalAdjusters.previousOrSame(DayOfWeek.MONDAY))
    return List(7) { monday.plusDays(it.toLong()) }
}

/** Whole Monday-to-Sunday weeks covering [month]. */
fun monthGrid(month: YearMonth): List<LocalDate> {
    val first = weekOf(month.atDay(1)).first()
    val last = weekOf(month.atEndOfMonth()).last()
    return generateSequence(first) { it.plusDays(1) }.takeWhile { it <= last }.toList()
}
