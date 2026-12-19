package com.fraudshield.app.ui

import android.app.Application
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.fraudshield.app.data.EmailRes
import com.fraudshield.app.data.Hist
import com.fraudshield.app.data.Item
import com.fraudshield.app.data.Repo
import kotlinx.coroutines.launch
import retrofit2.HttpException
import java.io.IOException

sealed interface UiState {
    data object Idle : UiState
    data object Loading : UiState
    data class Done(val res: EmailRes) : UiState
    data class Err(val msg: String) : UiState
}

class ScanVm(app: Application) : AndroidViewModel(app) {
    private val repo = Repo()
    private val hist = Hist(app)

    var text by mutableStateOf("")
    var sender by mutableStateOf("")
    var state by mutableStateOf<UiState>(UiState.Idle)
        private set
    var log by mutableStateOf(hist.all())
        private set

    fun scan() {
        if (text.isBlank()) return
        state = UiState.Loading
        viewModelScope.launch {
            state = try {
                val r = repo.scan(text, sender)
                hist.add(Item(System.currentTimeMillis(), text.trim().take(80), sender, r.verdict, r.scores.phishing))
                log = hist.all()
                UiState.Done(r)
            } catch (e: IOException) {
                UiState.Err("Can't reach server. Check it is running.")
            } catch (e: HttpException) {
                UiState.Err("Server error ${e.code()}")
            }
        }
    }

    fun load(t: String) {
        text = t
        Regex("""From:.*?([\w.+-]+@[\w-]+\.[\w.-]+)""").find(t)?.let {
            sender = it.groupValues[1]
        }
        scan()
    }

    fun clear() {
        text = ""
        sender = ""
        state = UiState.Idle
    }

    fun wipe() {
        hist.clear()
        log = emptyList()
    }
}