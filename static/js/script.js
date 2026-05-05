
function resetForm() {
    document.getElementById("form").reset();
    document.getElementById("resultCard").classList.remove("show");
}

document.getElementById("form").onsubmit = async (e) => {
    e.preventDefault();

    // Hide result and show loading
    document.getElementById("resultCard").classList.remove("show");
    document.getElementById("loading").style.display = "block";

    const data = {
        fever: document.getElementById('fever').checked ? 1 : 0,
        cough: document.getElementById('cough').checked ? 1 : 0,
        fatigue: document.getElementById('fatigue').checked ? 1 : 0,
        headache: document.getElementById('headache').checked ? 1 : 0,
        nausea: document.getElementById('nausea').checked ? 1 : 0,
        chills: document.getElementById('chills').checked ? 1 : 0,
        sore_throat: document.getElementById('sore_throat').checked ? 1 : 0,
        chest_pain: document.getElementById('chest_pain').checked ? 1 : 0,
        vomiting: document.getElementById('vomiting').checked ? 1 : 0,
        body_ache: document.getElementById('body_ache').checked ? 1 : 0,
        shortness_of_breath: document.getElementById('shortness_of_breath').checked ? 1 : 0,
        loss_of_appetite: document.getElementById('loss_of_appetite').checked ? 1 : 0,
        stomach_pain: document.getElementById('stomach_pain').checked ? 1 : 0,
        skin_rash: document.getElementById('skin_rash').checked ? 1 : 0,
        joint_pain: document.getElementById('joint_pain').checked ? 1 : 0
    };

    try {
        const response = await cdssFetchJson("/predict", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(data)
        });

        // Hide loading
        document.getElementById("loading").style.display = "none";

        if (response.status === "error") {
            alert("Validation Error: " + response.message);
            return;
        }

        const result = response.data;

        // Show card with animation
        document.getElementById("resultCard").classList.add("show");

        // Fill data
        document.getElementById("displayDisease").innerText = result.predicted_disease;
        document.getElementById("confidence").innerText = result.confidence + "%";
        document.getElementById("progressFill").style.width = result.confidence + "%";
        
        // Calculate Severity
        const severityLevel = result.confidence > 85 ? "High Severity" : "Moderate Severity";
        const severityBadge = document.getElementById("severityBadge");
        document.getElementById("severityLevel").innerText = severityLevel;
        severityBadge.className = result.confidence > 85 ? "severity-badge severity-high" : "severity-badge severity-moderate";

        // Populate New Prescription Paper
        document.getElementById("displayMedicine").innerText = result.medicine;
        document.getElementById("displayDosage").innerText = result.dosage;
        document.getElementById("displayAdvice").innerText = result.prescription;
        document.getElementById("displayInstructions").innerText = result.general_instructions;
        document.getElementById("currentDate").innerText = "Date: " + new Date().toLocaleDateString();
        
        // Random Patient Generation
        const patient = generateRandomPatient();
        document.getElementById("patientName").innerText = patient.name;
        document.getElementById("patientAgeGender").innerText = `${patient.age}Y / ${patient.gender}`;
        document.getElementById("patientId").innerText = "P-" + Math.floor(Math.random() * 900000 + 100000);

        // Save structured data to server automatically
        const saveResult = await saveToServer(result);
        currentPredictionId = saveResult;
        
        if (currentPredictionId) {
            document.getElementById("prescId").innerText = "CDSS-" + currentPredictionId.toString().padStart(6, '0');
        }

        // Notify user about local save
        console.log("PDF saved to local downloads folder");

        // Render Disease Info Panel
        renderDiseaseInfo(result.predicted_disease);

    } catch (error) {
        document.getElementById("loading").style.display = "none";
        alert("Error connecting to server");
    }
};

function generateRandomPatient() {
    const maleNames = ["John Doe", "James Smith", "Robert Brown", "Michael Wilson"];
    const femaleNames = ["Jane Doe", "Emily Davis", "Sarah Miller", "Jessica Taylor"];
    const gender = Math.random() > 0.5 ? "Male" : "Female";
    const name = gender === "Male" ? maleNames[Math.floor(Math.random() * maleNames.length)] : femaleNames[Math.floor(Math.random() * femaleNames.length)];
    const age = Math.floor(Math.random() * 60 + 18);
    return { name, age, gender };
}

function renderDiseaseInfo(diseaseName) {
    const container = document.getElementById("diseaseInfoPanel");
    const data = diseaseData[diseaseName];

    if (!data) {
        container.innerHTML = "";
        return;
    }

    const severityColor = data.severityScore > 80 ? "#ef4444" : (data.severityScore > 50 ? "#f59e0b" : "#10b981");

    container.innerHTML = `
        <div class="info-card">
            <div class="info-main">
                <span class="category-tag">${data.category}</span>
                <h2><i class="fa-solid ${data.icon}"></i> ${diseaseName}</h2>
                <p class="disease-description">${data.description}</p>
                
                <div class="info-grid">
                    <div class="info-section">
                        <h4><i class="fa fa-list-check"></i> Common Symptoms</h4>
                        <div class="tag-container">
                            ${data.symptoms.map(s => `<span class="info-tag">${s}</span>`).join('')}
                        </div>
                    </div>
                    <div class="info-section">
                        <h4><i class="fa fa-microscope"></i> Primary Causes</h4>
                        <div class="tag-container">
                            ${data.causes.map(c => `<span class="info-tag">${c}</span>`).join('')}
                        </div>
                    </div>
                </div>

                <div class="info-section" style="margin-top: 2rem;">
                    <h4><i class="fa fa-shield-halved"></i> Critical Precautions</h4>
                    <div class="tag-container">
                        ${data.precautions.map(p => `<span class="info-tag" style="background: rgba(16, 185, 129, 0.05); border-color: rgba(16, 185, 129, 0.2);">${p}</span>`).join('')}
                    </div>
                </div>
            </div>

            <div class="info-sidebar">
                <div class="sidebar-stat">
                    <label>Severity Level</label>
                    <div class="stat-value" style="color: ${severityColor}">
                        <i class="fa fa-gauge-high"></i> ${data.severity}
                    </div>
                    <div class="severity-meter">
                        <div class="severity-fill" style="width: ${data.severityScore}%; background: ${severityColor}"></div>
                    </div>
                </div>

                <div class="sidebar-stat">
                    <label>Recovery Window</label>
                    <div class="stat-value">
                        <i class="fa fa-calendar-check"></i> ${data.recovery}
                    </div>
                </div>

                <div class="warning-box">
                    <h5><i class="fa fa-triangle-exclamation"></i> Medical Warning</h5>
                    <p>${data.warning}</p>
                </div>
            </div>
        </div>
    `;
}

let currentPredictionId = null;

async function saveToServer(result) {
    try {
        const response = await cdssFetchJson("/save_prescription", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(result)
        });
        if (response.status === "success") {
            console.log("Prescription saved to history");
            return response.data.id;
        } else {
            console.error("Save failed:", response.message);
        }
    } catch (err) {
        console.error("Error saving history:", err);
    }
    return null;
}

async function downloadPDF() {
    const element  = document.getElementById("prescriptionPaper");
    const prescId  = document.getElementById("prescId").innerText;
    const disease  = document.getElementById("displayDisease").innerText;

    const btn = document.getElementById("downloadPdfBtn");
    const originalContent = btn.innerHTML;
    btn.innerHTML = '<i class="fa fa-spinner fa-spin"></i> Processing...';
    btn.disabled  = true;

    try {
        // ── 1. Capture the prescription card as a high-res canvas ──────────
        const canvas = await html2canvas(element, {
            scale           : 2,           // 2× for sharp output
            useCORS         : true,
            allowTaint      : true,
            backgroundColor : "#ffffff",   // force white bg so no transparency issues
            scrollX         : 0,
            scrollY         : -window.scrollY,
            logging         : false
        });

        // ── 2. Build jsPDF document ────────────────────────────────────────
        const { jsPDF } = window.jspdf;
        const pdf        = new jsPDF("p", "mm", "a4");

        const margin      = 10;                               // mm
        const pageW       = pdf.internal.pageSize.getWidth(); // 210 mm
        const pageH       = pdf.internal.pageSize.getHeight();// 297 mm
        const contentW    = pageW - margin * 2;

        // Convert canvas px → mm  (scale:2 means 2 canvas px = 1 screen px @ 96 dpi)
        // 1 inch = 25.4 mm, 96 px/in → 1 px = 25.4/96 mm ≈ 0.2646 mm
        const PX_TO_MM    = 25.4 / 96;
        const imgW_mm     = (canvas.width  / 2) * PX_TO_MM;
        const imgH_mm     = (canvas.height / 2) * PX_TO_MM;

        // Scale image to fill the content width of the page
        const fitRatio    = contentW / imgW_mm;
        const finalW      = contentW;
        const finalH      = imgH_mm * fitRatio;

        const contentH    = pageH - margin * 2;

        if (finalH <= contentH) {
            // ── Single page ─────────────────────────────────────────────────
            pdf.addImage(canvas.toDataURL("image/jpeg", 0.95),
                         "JPEG", margin, margin, finalW, finalH);
        } else {
            // ── Multi-page: slice canvas row by row ─────────────────────────
            // How many canvas px fit on one page?
            const pageH_px = Math.floor((contentH / finalH) * canvas.height);
            let yOffset    = 0;
            let pageNum    = 0;

            while (yOffset < canvas.height) {
                if (pageNum > 0) pdf.addPage();

                const sliceH_px = Math.min(pageH_px, canvas.height - yOffset);
                const slice      = document.createElement("canvas");
                slice.width      = canvas.width;
                slice.height     = sliceH_px;
                slice.getContext("2d").drawImage(
                    canvas,
                    0, yOffset, canvas.width, sliceH_px,
                    0, 0,       canvas.width, sliceH_px
                );

                const sliceH_mm = (sliceH_px / canvas.height) * finalH;
                pdf.addImage(slice.toDataURL("image/jpeg", 0.95),
                             "JPEG", margin, margin, finalW, sliceH_mm);

                yOffset += sliceH_px;
                pageNum++;
            }
        }

        // ── 3. Save ────────────────────────────────────────────────────────
        pdf.save(`CDSS_Prescription_${disease.replace(/\s+/g, "_")}_${prescId}.pdf`);

        btn.innerHTML    = '<i class="fa fa-check"></i> Downloaded';
        btn.style.background = "#10b981";
        setTimeout(() => {
            btn.innerHTML        = originalContent;
            btn.style.background = "";
            btn.disabled         = false;
        }, 3000);

    } catch (err) {
        console.error("PDF Error:", err);
        btn.innerHTML        = '<i class="fa fa-exclamation-triangle"></i> Error';
        btn.style.background = "#ef4444";
        btn.disabled         = false;
        setTimeout(() => {
            btn.innerHTML        = originalContent;
            btn.style.background = "";
        }, 3000);
    }
}

