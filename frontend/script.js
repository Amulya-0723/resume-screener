const API_BASE = 'http://127.0.0.1:8000';
let uploadedCandidates = [];

// Check server connection
async function checkServerConnection() {
    try {
        const response = await fetch(`${API_BASE}/`);
        if (response.ok) {
            document.getElementById('serverStatus').innerHTML = '<span style="color: #48bb78;">●</span> Online';
            return true;
        }
    } catch (error) {
        document.getElementById('serverStatus').innerHTML = '<span style="color: #f56565;">●</span> Offline';
        return false;
    }
}

// Refresh candidate list
async function refreshCandidates() {
    try {
        const response = await fetch(`${API_BASE}/candidates`);
        const data = await response.json();
        uploadedCandidates = data.candidates || [];
        
        const select = document.getElementById('candidateSelect');
        const compareSelect1 = document.getElementById('compareCandidate1');
        const compareSelect2 = document.getElementById('compareCandidate2');
        const explainSelect = document.getElementById('explainCandidateSelect');
        
        // Update main select
        if (select) select.innerHTML = '<option value="">Select a candidate</option>';
        if (compareSelect1) compareSelect1.innerHTML = '<option value="">Select Candidate 1</option>';
        if (compareSelect2) compareSelect2.innerHTML = '<option value="">Select Candidate 2</option>';
        if (explainSelect) explainSelect.innerHTML = '<option value="">Select candidate to explain</option>';
        
        uploadedCandidates.forEach(candidate => {
            const option = document.createElement('option');
            option.value = candidate.id;
            option.textContent = `${candidate.name} (${candidate.skills_count || 0} skills)`;
            
            if (select) select.appendChild(option.cloneNode(true));
            if (compareSelect1) compareSelect1.appendChild(option.cloneNode(true));
            if (compareSelect2) compareSelect2.appendChild(option.cloneNode(true));
            if (explainSelect) explainSelect.appendChild(option.cloneNode(true));
        });
        
        if (uploadedCandidates.length === 0 && select) {
            select.innerHTML = '<option value="">No candidates uploaded yet</option>';
        }
        
        // Update stats
        document.getElementById('candidateCount').textContent = uploadedCandidates.length;
        
        // Update dashboard stats
        await loadDashboardStats();
        
    } catch (error) {
        console.error('Error refreshing candidates:', error);
    }
}

// Load dashboard statistics
async function loadDashboardStats() {
    try {
        const response = await fetch(`${API_BASE}/dashboard_stats`);
        const stats = await response.json();
        
        const statsHtml = `
            <div class="stat-card">
                <i class="fas fa-code"></i>
                <div>
                    <div class="stat-value">${stats.total_unique_skills || 0}</div>
                    <div class="stat-label">Unique Skills</div>
                </div>
            </div>
            <div class="stat-card">
                <i class="fas fa-chart-line"></i>
                <div>
                    <div class="stat-value">${stats.rankings_performed || 0}</div>
                    <div class="stat-label">Rankings Done</div>
                </div>
            </div>
        `;
        
        const statsContainer = document.getElementById('dynamicStats');
        if (statsContainer) {
            statsContainer.innerHTML = statsHtml;
        }
        
        // Update unique skills count in top bar
        const uniqueSkillsEl = document.getElementById('uniqueSkillsCount');
        if (uniqueSkillsEl) {
            uniqueSkillsEl.textContent = stats.total_unique_skills || 0;
        }
        
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Upload resume
async function uploadResume() {
    const fileInput = document.getElementById('resumeFile');
    const candidateName = document.getElementById('candidateName').value;
    
    if (!fileInput.files[0]) {
        showAlert('uploadStatus', 'Please select a file first', 'error');
        return;
    }
    
    if (!candidateName) {
        showAlert('uploadStatus', 'Please enter candidate name', 'error');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    formData.append('candidate_name', candidateName);
    
    showAlert('uploadStatus', 'Uploading...', 'info');
    
    try {
        const response = await fetch(`${API_BASE}/upload_resume`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert('uploadStatus', `✅ ${data.message}`, 'success');
            document.getElementById('candidateName').value = '';
            fileInput.value = '';
            refreshCandidates();
        } else {
            showAlert('uploadStatus', `❌ Error: ${data.detail}`, 'error');
        }
    } catch (error) {
        showAlert('uploadStatus', `❌ Connection error: Make sure the server is running on ${API_BASE}`, 'error');
    }
}

// Rank candidates
async function rankCandidates() {
    const jobDescription = document.getElementById('jobDescription').value;
    const useBert = document.getElementById('rankingModel').value;
    
    if (!jobDescription) {
        alert('Please enter a job description');
        return;
    }
    
    if (uploadedCandidates.length === 0) {
        alert('No candidates uploaded. Please upload resumes first.');
        return;
    }
    
    // Show loading
    const resultsSection = document.getElementById('resultsSection');
    const resultsContent = document.getElementById('resultsContent');
    resultsSection.style.display = 'block';
    resultsContent.innerHTML = `
        <div class="loading">
            <div class="spinner"></div>
            <p>Analyzing resumes with AI...</p>
        </div>
    `;
    
    const formData = new FormData();
    formData.append('job_description', jobDescription);
    formData.append('use_bert', useBert);
    
    try {
        const response = await fetch(`${API_BASE}/rank`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            displayRankings(data);
            // Enable export button
            const exportBtn = document.getElementById('exportBtn');
            if (exportBtn) exportBtn.style.display = 'inline-block';
        } else {
            resultsContent.innerHTML = `<div class="alert alert-error">Error: ${data.detail}</div>`;
        }
    } catch (error) {
        resultsContent.innerHTML = `<div class="alert alert-error">Connection error: Make sure the server is running on ${API_BASE}</div>`;
    }
}

// Display rankings
function displayRankings(data) {
    const resultsContent = document.getElementById('resultsContent');
    const resultStats = document.getElementById('resultStats');
    
    resultStats.textContent = `Total: ${data.total_candidates} candidates | Model: ${data.model_used}`;
    
    let html = '';
    
    data.rankings.forEach(candidate => {
        const scorePercent = (candidate.score * 100).toFixed(1);
        const tfidfPercent = (candidate.tfidf_score * 100).toFixed(1);
        const bertPercent = candidate.bert_score ? (candidate.bert_score * 100).toFixed(1) : 'N/A';
        
        let medalIcon = '';
        if (candidate.rank === 1) medalIcon = '🏆';
        else if (candidate.rank === 2) medalIcon = '🥈';
        else if (candidate.rank === 3) medalIcon = '🥉';
        else medalIcon = '📄';
        
        html += `
            <div class="candidate-card" id="candidate-${candidate.candidate_id}">
                <div class="candidate-header">
                    <div class="candidate-name">
                        ${medalIcon} ${candidate.name}
                    </div>
                    <div class="candidate-rank">
                        Rank #${candidate.rank}
                    </div>
                </div>
                <div class="score-container">
                    <div class="score-badge">
                        <i class="fas fa-star"></i> <strong>Overall: ${scorePercent}%</strong>
                    </div>
                    <div class="score-badge">
                        <i class="fas fa-chart-line"></i> TF-IDF: ${tfidfPercent}%
                    </div>
                    ${candidate.bert_score ? `<div class="score-badge"><i class="fas fa-brain"></i> Semantic: ${bertPercent}%</div>` : ''}
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: ${scorePercent}%"></div>
                </div>
                <div style="margin-top: 15px; display: flex; gap: 10px;">
                    <button class="btn-small" onclick="explainRanking('${candidate.candidate_id}')">
                        <i class="fas fa-question-circle"></i> Explain Score
                    </button>
                    <button class="btn-small" onclick="viewCandidateDetails('${candidate.candidate_id}')">
                        <i class="fas fa-info-circle"></i> Details
                    </button>
                </div>
            </div>
        `;
    });
    
    resultsContent.innerHTML = html;
    
    // Animate progress bars
    setTimeout(() => {
        document.querySelectorAll('.progress-fill').forEach(bar => {
            const width = bar.style.width;
            bar.style.width = '0%';
            setTimeout(() => {
                bar.style.width = width;
            }, 100);
        });
    }, 100);
}

// Explain ranking
async function explainRanking(candidateId) {
    const jobDescription = document.getElementById('jobDescription').value;
    
    if (!jobDescription) {
        alert('Please enter a job description first');
        return;
    }
    
    const formData = new FormData();
    formData.append('candidate_id', candidateId);
    formData.append('job_description', jobDescription);
    
    const resultsContent = document.getElementById('resultsContent');
    resultsContent.innerHTML = `
        <div class="loading">
            <div class="spinner"></div>
            <p>Generating AI explanation...</p>
        </div>
    `;
    
    try {
        const response = await fetch(`${API_BASE}/explain_ranking`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            displayExplanation(data);
        } else {
            resultsContent.innerHTML = `<div class="alert alert-error">Error: ${data.detail}</div>`;
        }
    } catch (error) {
        resultsContent.innerHTML = `<div class="alert alert-error">Connection error</div>`;
    }
}

// Display explanation
function displayExplanation(data) {
    const html = `
        <div class="candidate-card">
            <div class="candidate-header">
                <div class="candidate-name">
                    <i class="fas fa-robot"></i> AI Explanation for ${data.candidate_name}
                </div>
                <div class="candidate-rank">
                    Score: ${(data.overall_score * 100).toFixed(1)}%
                </div>
            </div>
            
            <div class="skills-section">
                <h4><i class="fas fa-check-circle"></i> Matching Keywords</h4>
                <div>
                    ${data.explanation.matching_keywords.map(k => `<span class="skill-tag matched">✅ ${k}</span>`).join('')}
                </div>
            </div>
            
            <div class="skills-section">
                <h4><i class="fas fa-times-circle"></i> Missing Keywords</h4>
                <div>
                    ${data.explanation.missing_keywords.map(k => `<span class="skill-tag missing">❌ ${k}</span>`).join('')}
                </div>
            </div>
            
            <div class="skills-section">
                <h4><i class="fas fa-chart-line"></i> Score Breakdown</h4>
                <p>🔑 Keyword Match: ${data.explanation.keyword_match_score}%</p>
                <p>🧠 Semantic Match: ${data.explanation.semantic_match_score}%</p>
            </div>
            
            <div class="skills-section">
                <h4><i class="fas fa-lightbulb"></i> Improvement Suggestions</h4>
                <ul>
                    ${data.improvement_suggestions.map(s => `<li>📚 ${s}</li>`).join('')}
                </ul>
            </div>
            
            <button class="btn-primary" style="margin-top: 15px;" onclick="rankCandidates()">
                ← Back to Rankings
            </button>
        </div>
    `;
    
    document.getElementById('resultsContent').innerHTML = html;
    document.getElementById('resultStats').textContent = 'Explainable AI Analysis';
}

// View candidate details
async function viewCandidateDetails(candidateId) {
    try {
        const response = await fetch(`${API_BASE}/candidate_details/${candidateId}`);
        const data = await response.json();
        
        const resultsContent = document.getElementById('resultsContent');
        resultsContent.innerHTML = `
            <div class="candidate-card">
                <div class="candidate-header">
                    <div class="candidate-name">
                        <i class="fas fa-user-circle"></i> ${data.name}
                    </div>
                    <div class="candidate-rank">
                        ${data.skills.length} Skills Found
                    </div>
                </div>
                
                <div class="score-container">
                    <div class="score-badge">📄 ${data.filename}</div>
                    <div class="score-badge">📅 ${new Date(data.upload_date).toLocaleDateString()}</div>
                    <div class="score-badge">📖 ${data.statistics.reading_time_minutes} min read</div>
                </div>
                
                <div class="skills-section">
                    <h4><i class="fas fa-code"></i> Skills (${data.skills.length})</h4>
                    <div>
                        ${data.skills.map(skill => `<span class="skill-tag matched">💡 ${skill}</span>`).join('')}
                    </div>
                </div>
                
                <div class="skills-section">
                    <h4><i class="fas fa-file-alt"></i> Resume Preview</h4>
                    <p style="background: #f7fafc; padding: 15px; border-radius: 10px;">${data.text_preview}...</p>
                </div>
                
                <button class="btn-primary" style="margin-top: 15px;" onclick="rankCandidates()">
                    ← Back to Rankings
                </button>
            </div>
        `;
        
        document.getElementById('resultStats').textContent = 'Candidate Details';
        
    } catch (error) {
        console.error('Error loading candidate details:', error);
    }
}

// Compare candidates
async function compareCandidates() {
    const candidate1 = document.getElementById('compareCandidate1').value;
    const candidate2 = document.getElementById('compareCandidate2').value;
    const jobDescription = document.getElementById('compareJobDesc').value;
    
    if (!candidate1 || !candidate2) {
        alert('Please select two candidates to compare');
        return;
    }
    
    if (!jobDescription) {
        alert('Please enter a job description for comparison');
        return;
    }
    
    const formData = new FormData();
    formData.append('candidate_id_1', candidate1);
    formData.append('candidate_id_2', candidate2);
    formData.append('job_description', jobDescription);
    
    const resultsContent = document.getElementById('resultsContent');
    resultsContent.innerHTML = `<div class="loading"><div class="spinner"></div><p>Comparing candidates...</p></div>`;
    document.getElementById('resultsSection').style.display = 'block';
    
    try {
        const response = await fetch(`${API_BASE}/compare_candidates`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            displayComparison(data);
        } else {
            resultsContent.innerHTML = `<div class="alert alert-error">Error: ${data.detail}</div>`;
        }
    } catch (error) {
        resultsContent.innerHTML = `<div class="alert alert-error">Connection error</div>`;
    }
}

// Display comparison
function displayComparison(data) {
    const html = `
        <div class="candidate-card">
            <div class="candidate-header">
                <div class="candidate-name">📊 Candidate Comparison</div>
                <div class="candidate-rank">Winner: ${data.comparison.better_candidate}</div>
            </div>
            
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px;">
                <div style="background: #f7fafc; padding: 15px; border-radius: 10px;">
                    <h3>${data.candidate_1.name}</h3>
                    <p>Score: <strong>${data.candidate_1.score}%</strong></p>
                    <p>Matched Skills: ${data.candidate_1.matched_skills.length}</p>
                    <p>Missing Skills: ${data.candidate_1.missing_skills.length}</p>
                    <div style="margin-top: 10px;">
                        ${data.candidate_1.matched_skills.map(s => `<span class="skill-tag matched">✅ ${s}</span>`).join('')}
                    </div>
                </div>
                
                <div style="background: #f7fafc; padding: 15px; border-radius: 10px;">
                    <h3>${data.candidate_2.name}</h3>
                    <p>Score: <strong>${data.candidate_2.score}%</strong></p>
                    <p>Matched Skills: ${data.candidate_2.matched_skills.length}</p>
                    <p>Missing Skills: ${data.candidate_2.missing_skills.length}</p>
                    <div style="margin-top: 10px;">
                        ${data.candidate_2.matched_skills.map(s => `<span class="skill-tag matched">✅ ${s}</span>`).join('')}
                    </div>
                </div>
            </div>
            
            <div class="skills-section">
                <h4>🎯 Recommendation</h4>
                <p>${data.comparison.recommendation}</p>
                <p>Score difference: ${data.comparison.score_difference}%</p>
            </div>
            
            <button class="btn-primary" style="margin-top: 15px;" onclick="rankCandidates()">
                ← Back to Rankings
            </button>
        </div>
    `;
    
    document.getElementById('resultsContent').innerHTML = html;
    document.getElementById('resultStats').textContent = 'Candidate Comparison';
}

// Export to CSV
async function exportToCSV() {
    const jobDescription = document.getElementById('jobDescription').value;
    
    if (!jobDescription) {
        alert('Please enter a job description first');
        return;
    }
    
    window.location.href = `${API_BASE}/export_csv?job_description=${encodeURIComponent(jobDescription)}`;
}

// Optimize job description
async function optimizeJobDescription() {
    const jobDescription = document.getElementById('jobDescription').value;
    
    if (!jobDescription) {
        alert('Please enter a job description to optimize');
        return;
    }
    
    const formData = new FormData();
    formData.append('job_description', jobDescription);
    
    const resultsContent = document.getElementById('resultsContent');
    resultsContent.innerHTML = `<div class="loading"><div class="spinner"></div><p>Analyzing job description...</p></div>`;
    document.getElementById('resultsSection').style.display = 'block';
    
    try {
        const response = await fetch(`${API_BASE}/optimize_jd`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        const html = `
            <div class="candidate-card">
                <div class="candidate-header">
                    <div class="candidate-name">📝 Job Description Optimizer</div>
                    <div class="candidate-rank">${data.readability}</div>
                </div>
                
                <div class="skills-section">
                    <h4>📊 Statistics</h4>
                    <p>Word Count: ${data.word_count}</p>
                    <p>Readability: ${data.readability}</p>
                    <p>Est. Applicant Increase: ${data.estimated_applicants_increase}</p>
                </div>
                
                <div class="skills-section">
                    <h4>💡 Suggestions</h4>
                    <ul>
                        ${data.suggestions.map(s => `<li>${s}</li>`).join('')}
                    </ul>
                </div>
                
                <div class="skills-section">
                    <h4>🔧 Mentioned Skills</h4>
                    <div>
                        ${data.mentioned_skills.map(s => `<span class="skill-tag matched">💡 ${s}</span>`).join('')}
                    </div>
                </div>
                
                <div class="skills-section">
                    <h4>✨ Optimized Version</h4>
                    <p style="background: #f7fafc; padding: 15px; border-radius: 10px;">${data.optimized_version}</p>
                </div>
                
                <button class="btn-primary" style="margin-top: 15px;" onclick="rankCandidates()">
                    ← Back to Rankings
                </button>
            </div>
        `;
        
        resultsContent.innerHTML = html;
        document.getElementById('resultStats').textContent = 'Job Description Analysis';
        
    } catch (error) {
        resultsContent.innerHTML = `<div class="alert alert-error">Connection error</div>`;
    }
}

// Explain ranking from card (for the Explainable AI card)
async function explainRankingFromCard() {
    const candidateId = document.getElementById('explainCandidateSelect').value;
    const jobDescription = document.getElementById('explainJobDesc').value;
    
    if (!candidateId) {
        alert('Please select a candidate');
        return;
    }
    
    if (!jobDescription) {
        alert('Please enter a job description');
        return;
    }
    
    const formData = new FormData();
    formData.append('candidate_id', candidateId);
    formData.append('job_description', jobDescription);
    
    const resultsContent = document.getElementById('resultsContent');
    resultsContent.innerHTML = `<div class="loading"><div class="spinner"></div><p>Generating AI explanation...</p></div>`;
    document.getElementById('resultsSection').style.display = 'block';
    
    try {
        const response = await fetch(`${API_BASE}/explain_ranking`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            displayExplanation(data);
        } else {
            resultsContent.innerHTML = `<div class="alert alert-error">Error: ${data.detail}</div>`;
        }
    } catch (error) {
        resultsContent.innerHTML = `<div class="alert alert-error">Connection error</div>`;
    }
}

// Analyze skills
async function analyzeSkills() {
    const candidateId = document.getElementById('candidateSelect').value;
    const jobDescription = document.getElementById('analysisJobDesc').value;
    
    if (!candidateId) {
        alert('Please select a candidate');
        return;
    }
    
    if (!jobDescription) {
        alert('Please enter a job description for skill analysis');
        return;
    }
    
    const formData = new FormData();
    formData.append('candidate_id', candidateId);
    formData.append('job_description', jobDescription);
    
    const resultsSection = document.getElementById('resultsSection');
    const resultsContent = document.getElementById('resultsContent');
    resultsSection.style.display = 'block';
    resultsContent.innerHTML = `
        <div class="loading">
            <div class="spinner"></div>
            <p>Analyzing skills...</p>
        </div>
    `;
    
    try {
        const response = await fetch(`${API_BASE}/analyze_skills`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            displaySkillAnalysis(data);
        } else {
            resultsContent.innerHTML = `<div class="alert alert-error">Error: ${data.detail}</div>`;
        }
    } catch (error) {
        resultsContent.innerHTML = `<div class="alert alert-error">Connection error: Make sure the server is running</div>`;
    }
}

// Display skill analysis
function displaySkillAnalysis(data) {
    const matchPercent = (data.match_analysis.match_score * 100).toFixed(1);
    
    let html = `
        <div class="candidate-card">
            <div class="candidate-header">
                <div class="candidate-name">
                    <i class="fas fa-user-graduate"></i> ${data.candidate_name}
                </div>
                <div class="candidate-rank">
                    Match: ${matchPercent}%
                </div>
            </div>
            
            <div class="progress-bar">
                <div class="progress-fill" style="width: ${matchPercent}%"></div>
            </div>
            
            <div class="skills-section">
                <h4><i class="fas fa-check-circle"></i> Matched Skills (${data.match_analysis.total_matched}/${data.match_analysis.total_required})</h4>
                <div>
                    ${data.match_analysis.matched_skills.map(skill => `<span class="skill-tag matched">✅ ${skill}</span>`).join('')}
                    ${data.match_analysis.matched_skills.length === 0 ? '<p>No matching skills found</p>' : ''}
                </div>
            </div>
            
            <div class="skills-section">
                <h4><i class="fas fa-times-circle"></i> Missing Skills</h4>
                <div>
                    ${data.match_analysis.missing_skills.map(skill => `<span class="skill-tag missing">❌ ${skill}</span>`).join('')}
                    ${data.match_analysis.missing_skills.length === 0 ? '<p>🎉 Perfect match! All skills covered!</p>' : ''}
                </div>
            </div>
            
            <div class="skills-section">
                <h4><i class="fas fa-lightbulb"></i> Recommendations</h4>
                <p>${data.gap_analysis.suggestion || 'No specific recommendations'}</p>
                <ul style="margin-top: 10px;">
                    ${data.recommendations.map(rec => `<li>📚 ${rec}</li>`).join('')}
                </ul>
            </div>
            
            <button class="btn-primary" style="margin-top: 15px;" onclick="rankCandidates()">
                ← Back to Rankings
            </button>
        </div>
    `;
    
    document.getElementById('resultsContent').innerHTML = html;
    document.getElementById('resultStats').textContent = 'Skill Analysis Results';
    
    setTimeout(() => {
        const bar = document.querySelector('.progress-fill');
        if (bar) {
            const width = bar.style.width;
            bar.style.width = '0%';
            setTimeout(() => {
                bar.style.width = width;
            }, 100);
        }
    }, 100);
}

// Show alert message
function showAlert(elementId, message, type) {
    const element = document.getElementById(elementId);
    if (!element) return;
    
    const alertClass = type === 'success' ? 'alert-success' : (type === 'error' ? 'alert-error' : 'alert-info');
    element.innerHTML = `<div class="alert ${alertClass}">${message}</div>`;
    setTimeout(() => {
        if (element.innerHTML.includes(message)) {
            element.innerHTML = '';
        }
    }, 5000);
}

// File upload drag and drop
function setupDragAndDrop() {
    const dropZone = document.getElementById('fileUploadZone');
    if (dropZone) {
        dropZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropZone.style.borderColor = '#667eea';
            dropZone.style.background = 'rgba(102, 126, 234, 0.05)';
        });
        
        dropZone.addEventListener('dragleave', (e) => {
            e.preventDefault();
            dropZone.style.borderColor = '#cbd5e0';
            dropZone.style.background = 'transparent';
        });
        
        dropZone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropZone.style.borderColor = '#cbd5e0';
            dropZone.style.background = 'transparent';
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                document.getElementById('resumeFile').files = files;
                showAlert('uploadStatus', `File selected: ${files[0].name}`, 'success');
            }
        });
        
        dropZone.addEventListener('click', () => {
            document.getElementById('resumeFile').click();
        });
    }
}

// Preview file before upload
function previewFile() {
    const fileInput = document.getElementById('resumeFile');
    if (!fileInput.files[0]) return;
    
    const file = fileInput.files[0];
    const fileType = file.name.split('.').pop();
    const fileSize = (file.size / 1024 / 1024).toFixed(2);
    
    let fileInfo = document.getElementById('fileInfo');
    if (!fileInfo) {
        fileInfo = document.createElement('div');
        fileInfo.id = 'fileInfo';
        fileInput.parentNode.appendChild(fileInfo);
    }
    
    fileInfo.innerHTML = `
        <div style="background: #e2e8f0; padding: 10px; border-radius: 8px; margin-top: 10px;">
            <small>
                📄 ${file.name}<br>
                📊 ${fileType.toUpperCase()} • ${fileSize} MB
            </small>
        </div>
    `;
}

// Initialize on load
document.addEventListener('DOMContentLoaded', () => {
    checkServerConnection();
    refreshCandidates();
    setupDragAndDrop();
    
    // Add file preview listener
    const fileInput = document.getElementById('resumeFile');
    if (fileInput) {
        fileInput.addEventListener('change', previewFile);
    }
    
    // Auto-refresh candidates every 30 seconds
    setInterval(() => {
        refreshCandidates();
        checkServerConnection();
    }, 30000);
});

// Add small button styles
const style = document.createElement('style');
style.textContent = `
    .btn-small {
        background: #667eea;
        color: white;
        padding: 6px 12px;
        border: none;
        border-radius: 6px;
        cursor: pointer;
        font-size: 0.85rem;
        transition: all 0.2s;
        margin-right: 5px;
    }
    .btn-small:hover {
        background: #764ba2;
        transform: translateY(-1px);
    }
`;
document.head.appendChild(style);