package com.saruhan.ajanda

import android.app.Application
import androidx.room.Room
import com.saruhan.ajanda.data.AjandaDao
import com.saruhan.ajanda.data.Db
import com.saruhan.ajanda.data.Repository
import com.saruhan.ajanda.reminders.Reminders
import com.saruhan.ajanda.ui.Settings
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob

class AjandaApp : Application() {
    val scope = CoroutineScope(SupervisorJob() + Dispatchers.Default)
    val dao: AjandaDao by lazy { Room.databaseBuilder(this, Db::class.java, "ajanda.db").build().dao() }
    val reminders by lazy { Reminders(this) }
    val repository by lazy { Repository(dao, scope, reminders::sync) }
    val settings by lazy { Settings(this) }
}
