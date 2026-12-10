package com.fraudshield.app.ui

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel
import com.fraudshield.app.data.EmailRes

@Composable
fun ScanScreen(vm: ScanVm = viewModel()) {
    Column(
        Modifier.fillMaxSize().padding(16.dp).verticalScroll(rememberScrollState()),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Text("FraudShield", style = MaterialTheme.typography.headlineSmall)
        OutlinedTextField(
            value = vm.sender,
            onValueChange = { vm.sender = it },
            label = { Text("Sender (optional)") },
            singleLine = true,
            modifier = Modifier.fillMaxWidth()
        )
        OutlinedTextField(
            value = vm.text,
            onValueChange = { vm.text = it },
            label = { Text("Paste email text") },
            minLines = 8,
            modifier = Modifier.fillMaxWidth()
        )
        Button(
            onClick = vm::scan,
            enabled = vm.state !is UiState.Loading,
            modifier = Modifier.fillMaxWidth()
        ) { Text("Scan") }

        when (val s = vm.state) {
            UiState.Idle -> {}
            UiState.Loading -> Row(verticalAlignment = Alignment.CenterVertically) {
                CircularProgressIndicator(Modifier.size(20.dp))
                Spacer(Modifier.width(8.dp))
                Text("Checking...")
            }
            is UiState.Err -> Text(s.msg, color = MaterialTheme.colorScheme.error)
            is UiState.Done -> ResultCard(s.res)
        }
    }
}

@Composable
fun ResultCard(r: EmailRes) {
    val (bg, fg, label) = when (r.verdict) {
        "phishing" -> Triple(Color(0xFFD32F2F), Color.White, "Phishing - don't click any links")
        "suspicious" -> Triple(Color(0xFFF9A825), Color.Black, "Suspicious - be careful")
        "promotion" -> Triple(Color(0xFF757575), Color.White, "Bulk / promotional")
        else -> Triple(Color(0xFF2E7D32), Color.White, "Looks safe")
    }
    Card(
        colors = CardDefaults.cardColors(containerColor = bg),
        modifier = Modifier.fillMaxWidth()
    ) {
        Column(Modifier.padding(16.dp)) {
            Text(label, color = fg, style = MaterialTheme.typography.titleMedium)
            r.reason?.let { Text(it, color = fg) }
            Spacer(Modifier.height(8.dp))
            Text(
                "Safe %.2f | Phishing %.2f | Promo %.2f".format(
                    r.scores.safe, r.scores.phishing, r.scores.promotion
                ),
                color = fg
            )
        }
    }
}
