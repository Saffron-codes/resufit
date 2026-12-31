package com.saffroncodes.resufit

import android.os.Build
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Checkbox
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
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
                    DraftScreen(state, model, Modifier.padding(innerPadding))
                }
            }
        }
    }
}

@Composable
internal fun DraftScreen(state: DraftUiState, model: DraftViewModel, modifier: Modifier = Modifier) {
    val resolver = LocalContext.current.applicationContext.contentResolver
    val open = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) model.load(resolver, uri)
    }
    val save = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/pdf")) { uri ->
        if (uri != null) model.save(resolver, uri)
    }
    val scroll = rememberScrollState()
    Column(
        modifier = modifier.fillMaxSize().imePadding().verticalScroll(scroll).padding(24.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp)
    ) {
        Text("Fictional drafting proof", style = MaterialTheme.typography.headlineMedium)
        if (!BuildConfig.DEBUG) {
            Text("This research proof is available in debug builds.")
            return@Column
        }
        if (state.review == null) {
            Text("Use fictional data only. Generate sends the fixed example records to the development backend.")
            Text(FictionalFixture.request.jobDescription)
            Button(onClick = model::generate, enabled = !state.loading) {
                Text(draftActionLabel(state))
            }
            if (Build.VERSION.SDK_INT >= 35) {
                Text("Or open a trusted fictional PDF locally. Use 2–20 lines of selectable text. First line is the headline, second is the summary, remaining lines are highlights. No upload.")
                Button(onClick = { open.launch(arrayOf("application/pdf")) }, enabled = !state.loading) {
                    Text("Open local PDF")
                }
            } else {
                Text("Local PDF import requires Android 15 or later.")
            }
        } else {
            val review = state.review
            val approved = review.claims.count { it.approved }
            Text("Check every claim against its sources. Edits reset approval.")
            Text("$approved of ${review.claims.size} approved", style = MaterialTheme.typography.titleMedium)
            review.claims.forEachIndexed { index, claim ->
                val label = when (index) {
                    0 -> "Headline"
                    1 -> "Summary"
                    else -> "Highlight ${index - 1}"
                }
                OutlinedTextField(
                    value = claim.text,
                    onValueChange = { model.update(review.edit(index, it, claim.sourceIds)) },
                    label = { Text(label) },
                    enabled = !state.loading,
                    modifier = Modifier.fillMaxWidth()
                )
                var choosing by remember(review.claims.size, index) { mutableStateOf(false) }
                TextButton(onClick = { choosing = !choosing }) {
                    Text(if (choosing) "Close sources" else "Change sources")
                }
                state.records.forEach { record ->
                    val cited = record.id in claim.sourceIds
                    if (cited || choosing) {
                        Row {
                            if (choosing) {
                                Checkbox(
                                    checked = cited,
                                    enabled = !state.loading,
                                    modifier = Modifier.semantics {
                                        contentDescription = "Source ${record.id}: ${record.text} for $label"
                                    },
                                    onCheckedChange = { add ->
                                        val ids = if (add) claim.sourceIds + record.id else claim.sourceIds - record.id
                                        model.update(review.edit(index, claim.text, ids))
                                    }
                                )
                            }
                            Text("${record.id} · ${record.text}", style = MaterialTheme.typography.bodyMedium)
                        }
                    }
                }
                if (!review.canApprove(index)) {
                    Text("Provide text and a source. Limit ${if (index < 2) 2000 else 1000} characters.",
                        color = MaterialTheme.colorScheme.error)
                }
                Row {
                    Button(
                        onClick = { model.update(review.approve(index)) },
                        enabled = !state.loading && !claim.approved && review.canApprove(index)
                    ) { Text(if (claim.approved) "Approved" else "Approve") }
                    if (index >= 2) {
                        TextButton(onClick = { model.update(review.remove(index)) }, enabled = !state.loading) {
                            Text("Remove highlight")
                        }
                    }
                }
            }
            Button(
                onClick = { save.launch("reviewed-fictional-resume.pdf") },
                enabled = !state.loading && review.finished() != null
            ) { Text("Export reviewed PDF") }
            var confirm by remember { mutableStateOf(false) }
            TextButton(onClick = { if (confirm) model.update(null) else confirm = true }, enabled = !state.loading) {
                Text(if (confirm) "Confirm discard" else "Discard draft")
            }
            if (confirm) TextButton(onClick = { confirm = false }) { Text("Keep draft") }
        }
        if (state.loading) CircularProgressIndicator()
        state.message?.let { Text(it) }
        state.error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
    }
}
