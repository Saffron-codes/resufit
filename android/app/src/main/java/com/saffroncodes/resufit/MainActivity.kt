package com.saffroncodes.resufit

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModelProvider
import com.saffroncodes.resufit.ui.theme.ResuFitTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        val model = ViewModelProvider(this)[DraftViewModel::class.java]
        setContent {
            val state by model.state.collectAsState()
            ResuFitTheme {
                Scaffold(modifier = Modifier.fillMaxSize()) { innerPadding ->
                    DraftScreen(state, model::generate, Modifier.padding(innerPadding))
                }
            }
        }
    }
}

@Composable
internal fun DraftScreen(state: DraftUiState, generate: () -> Unit, modifier: Modifier = Modifier) {
    Column(
        modifier = modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(24.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp)
    ) {
        Text("Fictional drafting proof", style = MaterialTheme.typography.headlineMedium)
        Text("Research screen using fixed fictional career records and a fictional job description. Review every generated claim against its cited record.")
        if (BuildConfig.DEBUG) {
            Button(onClick = generate, enabled = !state.loading) {
                Text(draftActionLabel(state))
            }
        } else {
            Text("This research proof is available in debug builds.")
        }
        if (state.loading) {
            CircularProgressIndicator()
            Text("Generating fictional draft…")
        }
        state.error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        state.draft?.let { draft ->
            Text(draft.headline, style = MaterialTheme.typography.headlineSmall)
            Text("Headline sources: ${draft.headlineSourceIds.joinToString()}", style = MaterialTheme.typography.bodySmall)
            Text(draft.summary)
            Text("Summary sources: ${draft.summarySourceIds.joinToString()}", style = MaterialTheme.typography.bodySmall)
            Text("Highlights", style = MaterialTheme.typography.titleMedium)
            draft.highlights.forEach { highlight ->
                Text("• ${highlight.text}")
                Text("Source records: ${highlight.sourceIds.joinToString()}", style = MaterialTheme.typography.bodySmall)
            }
        }
    }
}

internal fun draftActionLabel(state: DraftUiState): String =
    if (state.error != null) "Retry fictional draft" else "Generate fictional draft"
