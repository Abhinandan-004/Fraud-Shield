package com.fraudshield.app.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import android.app.Application
import androidx.lifecycle.AndroidViewModel
import com.fraudshield.app.data.Hist
import com.fraudshield.app.data.Item

fun vc(v: String) = when (v) {
    "phishing" -> Color(0xFFD32F2F)
    "suspicious" -> Color(0xFFF9A825)
    "promotion" -> Color(0xFF757575)
    else -> Color(0xFF2E7D32)
}

@Composable
fun HistScreen(vm: ScanVm) {
    val fmt = remember { SimpleDateFormat("dd MMM, HH:mm", Locale.getDefault()) }
    Column(Modifier.fillMaxSize().padding(16.dp)) {
        Row(
            Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text("Recent scans", style = MaterialTheme.typography.headlineSmall)
            TextButton(onClick = vm::wipe, enabled = vm.log.isNotEmpty()) {
                Text("Clear all")
            }
        }
        if (vm.log.isEmpty()) {
            Text("Nothing scanned yet")
        } else {
            LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                items(vm.log) { i ->
                    Card(Modifier.fillMaxWidth()) {
                        Column(Modifier.padding(12.dp)) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Box(Modifier.size(10.dp).background(vc(i.verdict), CircleShape))
                                Spacer(Modifier.width(8.dp))
                                Text(
                                    i.verdict.replaceFirstChar { it.uppercase() },
                                    fontWeight = FontWeight.Bold
                                )
                                Spacer(Modifier.weight(1f))
                                Text(fmt.format(Date(i.t)), style = MaterialTheme.typography.bodySmall)
                            }
                            if (i.sender.isNotBlank()) {
                                Text(i.sender, style = MaterialTheme.typography.bodySmall)
                            }
                            Text(i.preview, maxLines = 2, overflow = TextOverflow.Ellipsis)
                        }
                    }
                }
            }
        }
    }
}