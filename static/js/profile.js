async function fetchProfileData() {
    try {
        const response = await cdssFetchJson("/api/profile");
        if (response.status === "success") {
            populateProfile(response.data);
        } else {
            console.error("Profile error:", response.message);
        }
    } catch (error) {
        console.error("Error fetching profile:", error);
    }
}

function populateProfile(data) {
    // User Card
    document.getElementById("profileName").innerText = data.name;
    document.getElementById("profileRole").innerText = data.role;
    document.getElementById("profileHospital").innerText = data.hospital;
    document.getElementById("profileEmail").innerText = data.email;

    // Stats
    document.getElementById("statTotal").innerText = data.stats.total_predictions;
    document.getElementById("statMost").innerText = data.stats.most_common_disease;
    document.getElementById("statAccuracy").innerText = data.stats.accuracy_score + "%";
    document.getElementById("statStreak").innerText = data.streak;

    // Prof Info
    document.getElementById("infoDept").innerText = data.department;
    document.getElementById("infoSpec").innerText = data.specialization;
    document.getElementById("infoExp").innerText = data.experience + " Years";
    document.getElementById("infoLicense").innerText = data.license_id;
    document.getElementById("infoLastLogin").innerText = data.last_login;

    // Badges
    const badgesContainer = document.getElementById("badgesContainer");
    if (data.badges && data.badges.length > 0) {
        badgesContainer.innerHTML = data.badges.map(badge => `
            <div class="badge-item" style="border-left: 4px solid ${badge.color}">
                <i class="fa ${badge.icon}" style="color: ${badge.color}"></i>
                <span>${badge.name}</span>
            </div>
        `).join("");
    }

    // Timeline
    const timeline = document.getElementById("activityTimeline");
    if (data.recent_activity && data.recent_activity.length > 0) {
        timeline.innerHTML = data.recent_activity.map(act => `
            <div class="timeline-item">
                <div class="timeline-dot"></div>
                <div class="timeline-content">
                    <h4>${act.action}</h4>
                    <span>${act.time}</span>
                </div>
            </div>
        `).join("");
    } else {
        timeline.innerHTML = `<p style="color: #64748b; font-size: 0.9rem;">No recent activity found.</p>`;
    }
}

// Initial fetch
fetchProfileData();
