package com.evo.unlink.mobile;

import android.app.Activity;
import android.content.Intent;
import android.database.Cursor;
import android.net.Uri;
import android.os.Bundle;
import android.provider.OpenableColumns;
import android.view.Gravity;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.Instant;
import java.util.HashSet;
import java.util.Set;

public final class MainActivity extends Activity {
    private interface Action {
        void run() throws Exception;
    }

    private static final int REQUEST_SCOPE = 101;
    private static final int REQUEST_HASH_FILE = 102;
    private static final int REQUEST_SAVE_DOCUMENT = 103;
    private static final int MAX_SCOPE_BYTES = 1024 * 1024;
    private static final long MAX_HASH_BYTES = 4L * 1024L * 1024L * 1024L;

    private static final String[][] TEST_CASES = {
        {"LINK-01", "Ownership enforcement", "Only the authenticated owner can request a link-state change."},
        {"LINK-02", "Provider binding", "A provider identity cannot be attached to the wrong game account."},
        {"LINK-03", "State transitions", "Document allowed link-state transitions and authoritative outcomes."},
        {"LINK-04", "Idempotency", "Repeated authorized requests do not create inconsistent state."},
        {"LINK-05", "Stale state", "Outdated client state cannot overwrite a newer authoritative state."},
        {"LINK-06", "Concurrency", "Concurrent changes preserve a consistent final mapping."},
        {"LINK-07", "Replay resistance", "A prior operation cannot be reused outside its intended context."},
        {"LINK-08", "Cross-account isolation", "An operation for one test account cannot affect another."},
        {"LINK-09", "Session/context binding", "A change is associated with the intended authenticated test account."},
        {"LINK-10", "Origin protections", "Browser-originated changes enforce expected origin and anti-CSRF controls."},
        {"LINK-11", "Recovery consistency", "Recovery does not silently restore a removed provider association."},
        {"LINK-12", "Error handling", "Failures do not expose secrets or unrelated account data."},
        {"LINK-13", "Rate controls", "Repeated state-change attempts are bounded and safely rejected."},
        {"LINK-14", "Auditability", "Successful and rejected changes produce attributable audit records."}
    };

    private TextView statusView;
    private EditText caseIdInput;
    private EditText noteInput;
    private JSONObject validatedScope;
    private String pendingDocumentContent;
    private String pendingDocumentName;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        buildInterface();
    }

    private void buildInterface() {
        ScrollView scroll = new ScrollView(this);
        LinearLayout content = new LinearLayout(this);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(dp(20), dp(24), dp(20), dp(24));
        scroll.addView(content);

        TextView title = new TextView(this);
        title.setText("EVØ ASSESSMENT COMPANION");
        title.setTextSize(22);
        title.setGravity(Gravity.START);
        content.addView(title);

        TextView subtitle = new TextView(this);
        subtitle.setText("Offline Android companion • local evidence only");
        subtitle.setTextSize(14);
        subtitle.setPadding(0, dp(6), 0, dp(14));
        content.addView(subtitle);

        addButton(content, "Import and validate private scope JSON", this::chooseScope);
        addButton(content, "Generate 14-case manual test plan", this::exportTestPlan);
        addButton(content, "Generate multi-provider unlink work order (manual only)", this::exportProviderWorkOrder);
        addButton(content, "Hash a selected evidence file (SHA-256)", this::chooseHashFile);

        TextView observationTitle = new TextView(this);
        observationTitle.setText("Manual observation");
        observationTitle.setTextSize(18);
        observationTitle.setPadding(0, dp(18), 0, dp(6));
        content.addView(observationTitle);

        caseIdInput = new EditText(this);
        caseIdInput.setSingleLine(true);
        caseIdInput.setHint("Case ID (e.g. LINK-01)");
        caseIdInput.setText("CODM-GLOBAL-TEST");
        content.addView(caseIdInput, new LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT
        ));

        noteInput = new EditText(this);
        noteInput.setHint("Observation note — never enter passwords, tokens, cookies, or personal data");
        noteInput.setMinLines(3);
        noteInput.setGravity(Gravity.TOP | Gravity.START);
        content.addView(noteInput, new LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT
        ));

        addButton(content, "Save observation locally", this::saveObservation);
        addButton(content, "Export local observation log", this::exportObservations);

        statusView = new TextView(this);
        statusView.setTextSize(13);
        statusView.setPadding(0, dp(18), 0, dp(12));
        statusView.setText("No scope loaded. Select a test-only scope file to begin.");
        content.addView(statusView);

        TextView limits = new TextView(this);
        limits.setText(
            "Safety limits: this app works offline. It has no Internet permission, does not sign in, " +
            "does not access CODM app-private data, does not collect credentials or session material, " +
            "does not contact Activision, and cannot unlink accounts. A checklist or local UI change " +
            "is not proof of server-side state."
        );
        limits.setTextSize(12);
        content.addView(limits);

        setContentView(scroll);
    }

    private void addButton(LinearLayout parent, String label, Action action) {
        Button button = new Button(this);
        button.setText(label);
        button.setAllCaps(false);
        button.setOnClickListener(view -> {
            try {
                action.run();
            } catch (Exception exception) {
                showError(exception);
            }
        });
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT
        );
        params.topMargin = dp(7);
        parent.addView(button, params);
    }

    private void chooseScope() {
        Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        intent.setType("*/*");
        startActivityForResult(intent, REQUEST_SCOPE);
    }

    private void chooseHashFile() {
        Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        intent.setType("*/*");
        startActivityForResult(intent, REQUEST_HASH_FILE);
    }

    private JSONObject validateScope(String raw) throws JSONException {
        JSONObject scope = new JSONObject(raw);
        if (!Boolean.TRUE.equals(scope.opt("test_only"))
            || !(scope.opt("environment") instanceof String)
            || !"test".equals(scope.optString("environment"))) {
            throw new IllegalArgumentException("Scope must set test_only=true and environment=test.");
        }
        Object caseIdValue = scope.opt("case_id");
        String caseId = caseIdValue instanceof String ? ((String) caseIdValue).trim() : "";
        if (caseId.isEmpty()) {
            throw new IllegalArgumentException("Scope case_id is missing.");
        }

        JSONArray assets = scope.optJSONArray("assets");
        if (assets == null || assets.length() == 0) {
            throw new IllegalArgumentException("Scope must include at least one explicitly scoped asset.");
        }
        for (int i = 0; i < assets.length(); i++) {
            JSONObject asset = assets.optJSONObject(i);
            Object identifier = asset == null ? null : asset.opt("identifier");
            if (!(identifier instanceof String) || ((String) identifier).trim().isEmpty()) {
                throw new IllegalArgumentException("Every scoped asset needs a non-empty string identifier.");
            }
        }

        JSONArray accounts = scope.optJSONArray("accounts");
        if (accounts == null || accounts.length() == 0) {
            throw new IllegalArgumentException("Scope must include at least one owned test-account alias.");
        }
        Set<String> aliases = new HashSet<>();
        for (int i = 0; i < accounts.length(); i++) {
            JSONObject account = accounts.optJSONObject(i);
            Object ownerConfirmed = account == null ? null : account.opt("owner_confirmed");
            Object aliasValue = account == null ? null : account.opt("alias");
            if (!Boolean.TRUE.equals(ownerConfirmed)
                || !(aliasValue instanceof String)
                || ((String) aliasValue).trim().isEmpty()) {
                throw new IllegalArgumentException(
                    "Every account needs a string alias and boolean owner_confirmed=true."
                );
            }
            String alias = ((String) aliasValue).trim();
            if (!aliases.add(alias)) {
                throw new IllegalArgumentException("Test-account aliases must be unique.");
            }
        }

        JSONArray activities = scope.optJSONArray("allowed_activities");
        if (activities == null) {
            throw new IllegalArgumentException("allowed_activities must be a JSON array.");
        }
        Set<String> allowed = new HashSet<>();
        allowed.add("static_apk_analysis");
        allowed.add("read_only_device_inventory");
        allowed.add("read_only_apk_export");
        allowed.add("manual_ui_observation");
        allowed.add("evidence_integrity");
        boolean recognized = false;
        for (int i = 0; i < activities.length(); i++) {
            Object value = activities.opt(i);
            if (!(value instanceof String)) {
                throw new IllegalArgumentException("Every allowed activity must be a string.");
            }
            if (allowed.contains((String) value)) {
                recognized = true;
            }
        }
        if (!recognized) {
            throw new IllegalArgumentException("Scope does not enable a recognized safe activity.");
        }
        scope.put("case_id", caseId);
        return scope;
    }

    private void exportTestPlan() throws JSONException {
        if (validatedScope == null) {
            throw new IllegalStateException("Import and validate scope.json first.");
        }
        JSONArray aliases = new JSONArray();
        JSONArray accounts = validatedScope.getJSONArray("accounts");
        for (int i = 0; i < accounts.length(); i++) {
            aliases.put(accounts.getJSONObject(i).getString("alias").trim());
        }

        JSONArray cases = new JSONArray();
        for (String[] definition : TEST_CASES) {
            JSONObject item = new JSONObject();
            item.put("id", definition[0]);
            item.put("area", definition[1]);
            item.put("objective", definition[2]);
            item.put("status", "not_run");
            item.put("observed_result", JSONObject.NULL);
            item.put("evidence_references", new JSONArray());
            item.put("server_side_confirmation", "unknown");
            cases.put(item);
        }

        JSONObject plan = new JSONObject();
        plan.put("schema_version", 1);
        plan.put("generated_at", Instant.now().toString());
        plan.put("case_id", validatedScope.getString("case_id").trim());
        plan.put("account_aliases", aliases);
        plan.put("execution_mode", "manual_authorized_test_only");
        plan.put("cases", cases);
        JSONArray guardrails = new JSONArray();
        guardrails.put("Use only assets and accounts explicitly in the written scope.");
        guardrails.put("Do not test third-party identity-provider infrastructure without its own authorization.");
        guardrails.put("Do not collect passwords, tokens, cookies, or session material.");
        guardrails.put("A client-side change is not proof of a server-side unlink.");
        guardrails.put("No network requests or account changes are performed by this companion.");
        plan.put("guardrails", guardrails);
        requestDocumentSave(plan.toString(2) + "\n", "evo-unlink-test-plan.json");
    }


    private void exportProviderWorkOrder() throws Exception {
        if (validatedScope == null) {
            throw new IllegalStateException("Import and validate scope.json first.");
        }
        JSONObject catalog = new JSONObject(readAsset("providers.json"));
        JSONArray aliases = new JSONArray();
        JSONArray accounts = validatedScope.getJSONArray("accounts");
        for (int i = 0; i < accounts.length(); i++) {
            aliases.put(accounts.getJSONObject(i).getString("alias").trim());
        }

        JSONObject workOrder = new JSONObject();
        workOrder.put("schema_version", 1);
        workOrder.put("generated_at", Instant.now().toString());
        workOrder.put("case_id", validatedScope.getString("case_id"));
        workOrder.put("environment", "test");
        workOrder.put("account_aliases", aliases);
        workOrder.put("requested_provider_selection", "multiple");
        workOrder.put("execution_mode", "manual_operator_handoff_only");
        workOrder.put("provider_work_orders", catalog.getJSONArray("providers"));

        JSONArray guardrails = new JSONArray();
        guardrails.put("No provider action is executed by this work order.");
        guardrails.put("Use only the scoped test accounts and the provider's own official controls.");
        guardrails.put("Never enter passwords, one-time codes, cookies, access tokens, refresh tokens, or session data into this companion.");
        guardrails.put("Do not automate login, bypass verification, replay requests, or call undocumented/private endpoints.");
        guardrails.put("Provider permission revocation is not automatically equivalent to removing the game-side account association.");
        guardrails.put("Do not mark an unlink successful based only on logout, cache clearing, UI disappearance, or a client-side message.");
        guardrails.put("Record unknown when independent server-side confirmation is unavailable.");
        workOrder.put("global_guardrails", guardrails);
        workOrder.put("status", "planned");
        workOrder.put("provider_action_executed", false);
        workOrder.put("server_state", "unknown");
        workOrder.put("independently_verified", false);
        requestDocumentSave(
            workOrder.toString(2) + "\n",
            "evo-unlink-multi-provider-work-order.json"
        );
    }

    private String readAsset(String name) throws java.io.IOException {
        ByteArrayOutputStream output = new ByteArrayOutputStream();
        try (InputStream input = getAssets().open(name)) {
            byte[] buffer = new byte[8192];
            int count;
            while ((count = input.read(buffer)) != -1) {
                if (output.size() + count > 512 * 1024) {
                    throw new java.io.IOException("Bundled provider catalog exceeds the 512 KiB safety limit.");
                }
                output.write(buffer, 0, count);
            }
        }
        return output.toString(StandardCharsets.UTF_8.name());
    }

    private void saveObservation() throws JSONException, java.io.IOException {
        String caseId = caseIdInput.getText().toString().trim();
        String note = noteInput.getText().toString().trim();
        if (caseId.isEmpty() || note.isEmpty()) {
            throw new IllegalArgumentException("Case ID and observation note are required.");
        }
        JSONObject record = new JSONObject();
        record.put("timestamp", Instant.now().toString());
        record.put("case_id", caseId);
        record.put("kind", "app_behavior");
        record.put("note", note);
        record.put("evidence", new JSONArray());

        File log = new File(getFilesDir(), "observations.jsonl");
        try (FileOutputStream output = new FileOutputStream(log, true)) {
            output.write((record.toString() + "\n").getBytes(StandardCharsets.UTF_8));
        }
        noteInput.setText("");
        setStatus("Observation saved in this app's private local storage.");
    }

    private void exportObservations() throws java.io.IOException {
        File log = new File(getFilesDir(), "observations.jsonl");
        if (!log.isFile()) {
            throw new IllegalStateException("No local observations have been saved yet.");
        }
        long size = log.length();
        if (size > 10L * 1024L * 1024L) {
            throw new IllegalStateException("Observation log exceeds the 10 MiB export safety limit.");
        }
        byte[] content = java.nio.file.Files.readAllBytes(log.toPath());
        requestDocumentSave(new String(content, StandardCharsets.UTF_8), "evo-observations.jsonl");
    }

    private void hashSelectedFile(Uri uri) {
        setStatus("Hashing selected file locally. Large files may take some time.");
        Thread worker = new Thread(() -> {
            try {
                MessageDigest digest = MessageDigest.getInstance("SHA-256");
                long total = 0;
                try (InputStream input = getContentResolver().openInputStream(uri)) {
                    if (input == null) {
                        throw new java.io.IOException("Unable to open the selected file.");
                    }
                    byte[] buffer = new byte[1024 * 1024];
                    int count;
                    while ((count = input.read(buffer)) != -1) {
                        total += count;
                        if (total > MAX_HASH_BYTES) {
                            throw new java.io.IOException("Selected file exceeds the 4 GiB safety limit.");
                        }
                        digest.update(buffer, 0, count);
                    }
                }
                StringBuilder hex = new StringBuilder();
                for (byte value : digest.digest()) {
                    hex.append(String.format("%02x", value & 0xff));
                }
                JSONObject manifest = new JSONObject();
                manifest.put("algorithm", "SHA-256");
                manifest.put("file_name", displayName(uri));
                manifest.put("size_bytes", total);
                manifest.put("sha256", hex.toString());
                manifest.put("created_at", Instant.now().toString());
                manifest.put("read_only", true);
                String output = manifest.toString(2) + "\n";
                runOnUiThread(() -> {
                    setStatus("SHA-256 calculated. Choose where to save the hash record.");
                    requestDocumentSave(output, "evo-file-hash.json");
                });
            } catch (Exception exception) {
                runOnUiThread(() -> showError(exception));
            }
        }, "evo-evidence-hash");
        worker.start();
    }

    private String displayName(Uri uri) {
        try (Cursor cursor = getContentResolver().query(uri, null, null, null, null)) {
            if (cursor != null && cursor.moveToFirst()) {
                int index = cursor.getColumnIndex(OpenableColumns.DISPLAY_NAME);
                if (index >= 0) {
                    String value = cursor.getString(index);
                    if (value != null && !value.trim().isEmpty()) {
                        return value;
                    }
                }
            }
        } catch (Exception ignored) {
            // The content provider may not expose a display name.
        }
        return "selected-file";
    }

    private void requestDocumentSave(String content, String fileName) {
        pendingDocumentContent = content;
        pendingDocumentName = fileName;
        Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT);
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        intent.setType(fileName.endsWith(".jsonl") ? "application/x-ndjson" : "application/json");
        intent.putExtra(Intent.EXTRA_TITLE, fileName);
        startActivityForResult(intent, REQUEST_SAVE_DOCUMENT);
    }

    private void writeDocument(Uri uri) throws java.io.IOException {
        if (pendingDocumentContent == null) {
            throw new IllegalStateException("No pending document content.");
        }
        try (OutputStream output = getContentResolver().openOutputStream(uri, "w")) {
            if (output == null) {
                throw new java.io.IOException("Unable to open destination document.");
            }
            output.write(pendingDocumentContent.getBytes(StandardCharsets.UTF_8));
            output.flush();
        }
        String savedName = pendingDocumentName;
        pendingDocumentContent = null;
        pendingDocumentName = null;
        setStatus("Saved " + savedName + " using Android's document picker.");
    }

    @Override
    @SuppressWarnings("deprecation")
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (resultCode != RESULT_OK || data == null || data.getData() == null) {
            return;
        }
        Uri uri = data.getData();
        try {
            if (requestCode == REQUEST_SCOPE) {
                String raw = readText(uri, MAX_SCOPE_BYTES);
                validatedScope = null;
                validatedScope = validateScope(raw);
                caseIdInput.setText(validatedScope.optString("case_id", "CODM-GLOBAL-TEST"));
                setStatus("Scope validated: " + validatedScope.optString("case_id"));
            } else if (requestCode == REQUEST_HASH_FILE) {
                hashSelectedFile(uri);
            } else if (requestCode == REQUEST_SAVE_DOCUMENT) {
                writeDocument(uri);
            }
        } catch (Exception exception) {
            showError(exception);
        }
    }

    private String readText(Uri uri, int maxBytes) throws java.io.IOException {
        ByteArrayOutputStream output = new ByteArrayOutputStream();
        try (InputStream input = getContentResolver().openInputStream(uri)) {
            if (input == null) {
                throw new java.io.IOException("Unable to read selected scope file.");
            }
            byte[] buffer = new byte[8192];
            int count;
            while ((count = input.read(buffer)) != -1) {
                if (output.size() + count > maxBytes) {
                    throw new java.io.IOException("Scope file exceeds the 1 MiB safety limit.");
                }
                output.write(buffer, 0, count);
            }
        }
        return output.toString(StandardCharsets.UTF_8.name());
    }

    private void setStatus(String message) {
        statusView.setText(message);
    }

    private void showError(Exception exception) {
        String message = exception.getMessage();
        if (message == null || message.trim().isEmpty()) {
            message = exception.getClass().getSimpleName();
        }
        setStatus("Error: " + message);
        Toast.makeText(this, message, Toast.LENGTH_LONG).show();
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }
}
