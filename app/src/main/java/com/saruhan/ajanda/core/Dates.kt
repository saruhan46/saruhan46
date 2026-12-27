package com.saruhan.ajanda.core

import java.time.DayOfWeek
import java.time.LocalDate
import java.time.YearMonth
import java.time.temporal.TemporalAdjusters
import java.util.Locale

/** Many languages write days and months small, but these start a line. */
private fun String.capital() = replaceFirstChar { it.titlecase(Lang.current.lang.locale) }

fun LocalDate.long(): String = format(Lang.current.format("d MMMM EEEE")).capital()
fun LocalDate.longWithYear(): String = format(Lang.current.format("d MMMM EEEE yyyy")).capital()
fun LocalDate.short(): String = format(Lang.current.format("d MMM"))
fun LocalDate.weekday(): String = format(Lang.current.format("EEE"))
fun YearMonth.label(): String = format(Lang.current.format("LLLL yyyy")).capital()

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
