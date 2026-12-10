package com.fraudshield.app.ui

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.fraudshield.app.data.EmailRes
import com.fraudshield.app.data.Repo
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch

sealed interface UiState {
    data object Idle : UiState
    data object Loading : UiState
    data class Done(val res: EmailRes) : UiState
    data class Err(val msg: String) : UiState
}

class ScanVm @JvmOverloads constructor(
    private val repo: Repo = Repo()
) : ViewModel() {

    var sender by mutableStateOf("")
    var text by mutableStateOf("")
    var state by mutableStateOf<UiState>(UiState.Idle)
        private set

    fun scan() {
        val body = text.trim()
        if (body.isEmpty()) {
            state = UiState.Err("Please paste email text to scan")
            return
        }
        if (state is UiState.Loading) return

        viewModelScope.launch {
            state = UiState.Loading
            state = try {
                UiState.Done(repo.scan(body, sender))
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                UiState.Err(e.message?.takeIf { it.isNotBlank() } ?: "Scan failed")
            }
        }
    }
}
