package com.fraudshield.app.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.consumeWindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.List
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material3.Icon
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import com.fraudshield.app.ui.theme.Bg1
import com.fraudshield.app.ui.theme.Bg2

@Composable
fun Home(vm: ScanVm) {
    var tab by rememberSaveable { mutableIntStateOf(0) }
    val nav = listOf(
        "Home" to Icons.Default.Home,
        "Scan" to Icons.Default.Search,
        "Activity" to Icons.Default.List,
        "Settings" to Icons.Default.Settings
    )
    LaunchedEffect(vm.state) {
        if (vm.state is UiState.Loading) tab = 1
    }
    Box(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Bg1, Bg2)))) {
        Scaffold(
            containerColor = Color.Transparent,
            bottomBar = {
                NavigationBar(containerColor = Color.White) {
                    nav.forEachIndexed { i, (n, ic) ->
                        NavigationBarItem(
                            selected = tab == i,
                            onClick = { tab = i },
                            icon = { Icon(ic, n) },
                            label = { Text(n) }
                        )
                    }
                }
            }
        ) { pad ->
            Box(Modifier.padding(pad).consumeWindowInsets(pad).imePadding().fillMaxSize()) {
                when (tab) {
                    0 -> Dash(vm) { tab = it }
                    1 -> ScanScreen(vm)
                    2 -> HistScreen(vm)
                    else -> SetScreen()
                }
            }
        }
    }
}