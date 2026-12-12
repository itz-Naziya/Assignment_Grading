const API_URL = "http://localhost:8000";

async function refreshAssignmentsTable() {
    const container = document.getElementById('table-container');
    container.innerHTML = '<p>Loading assignments...</p>';
    try {
        const response = await fetch(`${API_URL}/assignments`);
        const data = await response.json();

        if (data.length === 0) {
            container.innerHTML = '<p>No assignments found.</p>';
            return;
        }

        let html = `
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Author</th>
                        <th>Topic</th>
                        <th>Status</th>
                        <th>Created At</th>
                    </tr>
                </thead>
                <tbody>
        `;

        html += data.map(item => `
            <tr>
                <td><small>${item.id.substring(0, 8)}...</small></td>
                <td><strong>${item.author}</strong></td>
                <td>${item.topic}</td>
                <td><span class="status-badge status-${item.status}">${item.status}</span></td>
                <td>${new Date(item.created_at).toLocaleString()}</td>
            </tr>
        `).join('');

        html += '</tbody></table>';
        container.innerHTML = html;
    } catch (e) {
        container.innerHTML = '<p style="color: var(--danger)">Failed to load data.</p>';
    }
}

async function refreshReportsTable() {
    const container = document.getElementById('table-container');
    container.innerHTML = '<p>Loading reports...</p>';
    try {
        const response = await fetch(`${API_URL}/reports`);
        const data = await response.json();

        if (data.length === 0) {
            container.innerHTML = '<p>No reports found.</p>';
            return;
        }

        let html = `
            <table>
                <thead>
                    <tr>
                        <th>Author</th>
                        <th>Topic</th>
                        <th>Grade</th>
                        <th>Summary</th>
                        <th>Date</th>
                    </tr>
                </thead>
                <tbody>
        `;

        html += data.map(item => `
            <tr>
                <td><strong>${item.author}</strong></td>
                <td>${item.topic}</td>
                <td><span class="status-badge status-graded">${item.grade}</span></td>
                <td><small>${item.summary}</small></td>
                <td>${new Date(item.generated_at).toLocaleString()}</td>
            </tr>
        `).join('');

        html += '</tbody></table>';
        container.innerHTML = html;
    } catch (e) {
        container.innerHTML = '<p style="color: var(--danger)">Failed to load data.</p>';
    }
}

async function refreshBackupsTable() {
    const container = document.getElementById('table-container');
    container.innerHTML = '<p>Loading backups...</p>';
    try {
        const response = await fetch(`${API_URL}/backups`);
        const data = await response.json();

        if (data.length === 0) {
            container.innerHTML = '<p>No backups found.</p>';
            return;
        }

        let html = `
            <table>
                <thead>
                    <tr>
                        <th>Backup ID</th>
                        <th>Path</th>
                        <th>Status</th>
                        <th>Date</th>
                    </tr>
                </thead>
                <tbody>
        `;

        html += data.map(item => `
            <tr>
                <td><small>${item.id.substring(0, 8)}...</small></td>
                <td><small>${item.path}</small></td>
                <td><span class="status-badge status-verified">${item.status}</span></td>
                <td>${new Date(item.created_at).toLocaleString()}</td>
            </tr>
        `).join('');

        html += '</tbody></table>';
        container.innerHTML = html;
    } catch (e) {
        container.innerHTML = '<p style="color: var(--danger)">Failed to load data.</p>';
    }
}

async function createAssignment() {
    const name = prompt("Enter student name:", "John Doe");
    const topic = prompt("Enter assignment topic:", "Airflow Basics");
    if (!name || !topic) return;

    try {
        await fetch(`${API_URL}/assignments/create`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, topic })
        });
        refreshAssignmentsTable();
    } catch (e) {
        alert("Error creating assignment");
    }
}
