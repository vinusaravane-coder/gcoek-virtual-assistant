document.addEventListener('DOMContentLoaded', () => {
    const $ = (id) => document.getElementById(id);

    // --- Tab Switching ---
    const navBtns = document.querySelectorAll('.nav-btn');
    const tabPanes = document.querySelectorAll('.tab-pane');

    navBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            navBtns.forEach(b => b.classList.remove('active'));
            tabPanes.forEach(p => p.classList.remove('active'));
            
            btn.classList.add('active');
            const targetId = `tab-${btn.dataset.tab}`;
            $(targetId).classList.add('active');
        });
    });

    // --- Helper for API calls ---
    async function apiCall(endpoint, payload) {
        const res = await fetch(endpoint, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        if (!res.ok || data.error) throw new Error(data.error || 'API Error');
        return data;
    }

    // --- Study Planner ---
    const planForm = $('planForm');
    if (planForm) {
        planForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const btn = $('btnGeneratePlan');
            btn.disabled = true;
            btn.textContent = 'Generating...';
            
            try {
                const data = await apiCall('/api/study/plan', {
                    topic: $('planTopic').value,
                    days: parseInt($('planDays').value)
                });
                
                const p = data.plan;
                const pId = data.plan_id;
                
                let html = `
                <div class="plan-card" style="border: 1px solid var(--border); padding:1.5rem; border-radius:12px; background:var(--bot-bg); margin-top: 1.5rem;">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1rem; border-bottom:1px solid var(--border); padding-bottom:0.75rem;">
                        <h4 style="margin:0; font-size:1.2rem; color:var(--accent);">🎉 New Plan: ${p.topic} (${p.days_count || $('planDays').value} Days)</h4>
                        <span style="font-size:0.8rem; color:var(--muted);">Just Generated</span>
                    </div>`;

                if (p.priorities && p.priorities.length) {
                    html += `
                    <div class="plan-meta-section" style="margin-bottom:1rem;">
                        <strong>🎯 Topic Priorities:</strong>
                        <ul style="margin:0.25rem 0 0.5rem 0; padding-left:1.25rem; font-size:0.9rem; color:var(--text);">
                            ${p.priorities.map(pri => `<li>${pri}</li>`).join('')}
                        </ul>
                    </div>`;
                }

                if (p.revision_reminders && p.revision_reminders.length) {
                    html += `
                    <div class="plan-meta-section" style="margin-bottom:1rem;">
                        <strong>⏰ Revision Reminders:</strong>
                        <ul style="margin:0.25rem 0 0.5rem 0; padding-left:1.25rem; font-size:0.9rem; color:var(--text);">
                            ${p.revision_reminders.map(rem => `<li>${rem}</li>`).join('')}
                        </ul>
                    </div>`;
                }

                if (p.break_suggestions && p.break_suggestions.length) {
                    html += `
                    <div class="plan-meta-section" style="margin-bottom:1.5rem;">
                        <strong>🧘 AI Break & Wellness Tips:</strong>
                        <ul style="margin:0.25rem 0 0.5rem 0; padding-left:1.25rem; font-size:0.9rem; color:var(--text);">
                            ${p.break_suggestions.map(brk => `<li>${brk}</li>`).join('')}
                        </ul>
                    </div>`;
                }

                html += `<div class="days-timeline" style="display:flex; flex-direction:column; gap:1rem;">
                    <strong>📅 Daily Breakdown & Tasks:</strong>`;

                if (p.days && Array.isArray(p.days)) {
                    p.days.forEach(d => {
                        const topicsText = Array.isArray(d.topics) ? d.topics.join(', ') : d.topics;
                        html += `
                        <div class="timeline-day" style="background:var(--bg); padding:1rem; border-radius:8px; border:1px solid var(--border);">
                            <h5 style="margin:0 0 0.5rem 0; color:var(--accent);">Day ${d.day}</h5>
                            <p style="margin:0 0 0.5rem 0; font-size:0.85rem; color:var(--muted);"><strong>Topics:</strong> ${topicsText}</p>
                            <div class="timeline-tasks" style="display:flex; flex-direction:column; gap:0.4rem; margin-top:0.5rem;">
                                ${d.activities.map((act, actIdx) => `
                                <label style="display:flex; align-items:center; gap:0.5rem; font-size:0.85rem; cursor:pointer;">
                                    <input type="checkbox" class="task-checkbox" data-plan-id="${pId}" data-day="${d.day}" data-index="${actIdx + 1}" onchange="syncTaskCheckbox(this)">
                                    <span>${act}</span>
                                </label>
                                `).join('')}
                            </div>
                        </div>`;
                    });
                }
                
                html += `</div>
                    <div class="plan-progress" style="margin-top:1.5rem; display:flex; align-items:center; gap:1rem;">
                        <div class="progress-bar-bg" style="height:8px; background:rgba(255,255,255,0.1); border-radius:4px; overflow:hidden; flex:1; margin:0;">
                            <div class="progress-bar-fill" id="progress-fill-${pId}" style="height:100%; background:var(--accent); width:0%; transition:width 0.4s ease;"></div>
                        </div>
                        <span style="font-size:0.85rem; font-weight:600; color:var(--accent);" id="progress-text-${pId}">0% Complete</span>
                    </div>
                </div>`;

                $('planResult').innerHTML = html;
                window.updatePlanProgress(pId);
                
                const refreshTip = document.createElement('p');
                refreshTip.className = 'hint';
                refreshTip.style.marginTop = '0.5rem';
                refreshTip.style.color = 'var(--accent)';
                refreshTip.textContent = '💡 Refresh the page to see this plan listed permanently under "Saved Study Schedules".';
                $('planResult').appendChild(refreshTip);
            } catch(e) {
                alert(e.message);
            } finally {
                btn.disabled = false;
                btn.textContent = 'Generate Plan';
            }
        });
    }

    // --- Task Completion and Progress Indicators ---
    window.syncTaskCheckbox = (checkbox) => {
        const planId = checkbox.dataset.planId;
        const day = checkbox.dataset.day;
        const index = checkbox.dataset.index;
        const key = `gcoek_plan_${planId}_day_${day}_task_${index}`;
        
        localStorage.setItem(key, checkbox.checked ? 'true' : 'false');
        window.updatePlanProgress(planId);
    };

    window.updatePlanProgress = (planId) => {
        const checkboxes = document.querySelectorAll(`.task-checkbox[data-plan-id="${planId}"]`);
        if (!checkboxes.length) return;
        
        let checkedCount = 0;
        checkboxes.forEach(cb => {
            if (cb.checked) checkedCount++;
        });
        
        const pct = Math.round((checkedCount / checkboxes.length) * 100);
        const fill = document.getElementById(`progress-fill-${planId}`);
        const text = document.getElementById(`progress-text-${planId}`);
        
        if (fill) fill.style.width = `${pct}%`;
        if (text) text.textContent = `${pct}% Complete`;
    };

    function initProgress() {
        const checkboxes = document.querySelectorAll('.task-checkbox');
        checkboxes.forEach(cb => {
            const planId = cb.dataset.planId;
            const day = cb.dataset.day;
            const index = cb.dataset.index;
            const key = `gcoek_plan_${planId}_day_${day}_task_${index}`;
            
            if (localStorage.getItem(key) === 'true') {
                cb.checked = true;
            }
        });
        
        const planIds = new Set();
        checkboxes.forEach(cb => planIds.add(cb.dataset.planId));
        planIds.forEach(id => window.updatePlanProgress(id));
    }

    // --- PDF Summarizer ---
    const uploadForm = $('uploadForm');
    if (uploadForm) {
        uploadForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const btn = $('btnUploadPdf');
            const fileInput = $('pdfFile');
            if (!fileInput.files.length) return;

            btn.disabled = true;
            btn.textContent = 'Summarizing...';
            
            const formData = new FormData();
            formData.append('file', fileInput.files[0]);

            try {
                const res = await fetch('/api/study/upload', {
                    method: 'POST',
                    body: formData
                });
                const data = await res.json();
                if (!res.ok || data.error) throw new Error(data.error || 'Upload failed');
                
                $('pdfResult').innerHTML = `
                    <div class="card">
                        <h3>Summary of ${data.filename}</h3>
                        <div class="summary-text" style="white-space: pre-wrap; line-height: 1.6;">${data.summary}</div>
                    </div>
                `;
            } catch(e) {
                alert(e.message);
            } finally {
                btn.disabled = false;
                btn.textContent = 'Summarize PDF';
            }
        });
    }

    // --- MCQ Quiz Generator ---
    let currentQuiz = null;
    let quizTopic = "";
    let quizDifficulty = "";

    const quizForm = $('quizForm');
    if (quizForm) {
        quizForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const btn = $('btnGenerateQuiz');
            btn.disabled = true;
            btn.textContent = 'Generating...';
            
            quizTopic = $('quizTopic').value;
            quizDifficulty = $('quizDifficulty').value;

            try {
                const data = await apiCall('/api/study/quiz', { topic: quizTopic, difficulty: quizDifficulty });
                currentQuiz = data.quiz;
                
                let html = `<h2>Quiz: ${quizTopic}</h2>`;
                if(currentQuiz.quiz && Array.isArray(currentQuiz.quiz)) {
                    currentQuiz.quiz.forEach((q, idx) => {
                        html += `
                        <div class="quiz-question" data-index="${idx}">
                            <p>${idx + 1}. ${q.question}</p>
                            <div class="quiz-options">
                                ${q.options.map((opt, oIdx) => `
                                    <button class="quiz-option" onclick="selectOption(this, ${idx}, '${opt.replace(/'/g, "\\'")}')">${opt}</button>
                                `).join('')}
                            </div>
                        </div>`;
                    });
                    html += `<button class="btn primary" id="btnSubmitQuiz" onclick="submitQuiz()">Submit Answers</button>`;
                } else {
                    html += `<pre>${JSON.stringify(currentQuiz, null, 2)}</pre>`;
                }
                $('quizResult').innerHTML = html;
            } catch(e) {
                alert(e.message);
            } finally {
                btn.disabled = false;
                btn.textContent = 'Generate Quiz';
            }
        });
    }

    window.selectOption = (btn, qIdx, selectedVal) => {
        if (!currentQuiz) return;
        currentQuiz.quiz[qIdx].userAnswer = selectedVal;
        
        // Highlight selection
        const options = btn.parentElement.querySelectorAll('.quiz-option');
        options.forEach(o => o.classList.remove('selected'));
        btn.classList.add('selected');
    };

    window.submitQuiz = async () => {
        if (!currentQuiz || !currentQuiz.quiz) return;
        const btn = $('btnSubmitQuiz');
        btn.disabled = true;

        let score = 0;
        const total = currentQuiz.quiz.length;

        currentQuiz.quiz.forEach((q, idx) => {
            const qDiv = document.querySelector(`.quiz-question[data-index="${idx}"]`);
            const options = qDiv.querySelectorAll('.quiz-option');
            
            options.forEach(opt => {
                const text = opt.textContent;
                opt.disabled = true; // disable further clicks
                if (text === q.correct) {
                    opt.classList.add('correct');
                } else if (text === q.userAnswer && q.userAnswer !== q.correct) {
                    opt.classList.add('wrong');
                }
            });

            if (q.userAnswer === q.correct) {
                score++;
            }
        });

        const resultHtml = document.createElement('div');
        resultHtml.innerHTML = `<h3>You scored ${score} out of ${total}!</h3>`;
        $('quizResult').appendChild(resultHtml);

        // Save score to DB
        try {
            await apiCall('/api/study/quiz/submit', {
                topic: quizTopic,
                score: score,
                total: total,
                difficulty: quizDifficulty
            });
        } catch(e) {
            console.error('Failed to save score:', e);
        }
    };

    // --- Viva Prep ---
    const vivaForm = $('vivaForm');
    if (vivaForm) {
        vivaForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const btn = $('btnGenerateViva');
            btn.disabled = true;
            btn.textContent = 'Generating...';
            
            try {
                const data = await apiCall('/api/study/viva', {
                    topic: $('vivaTopic').value
                });
                
                let html = `<h2>Viva Prep: ${$('vivaTopic').value}</h2>`;
                if(data.viva && data.viva.viva && Array.isArray(data.viva.viva)) {
                    data.viva.viva.forEach((q, idx) => {
                        html += `
                        <div class="viva-item">
                            <h4>Q${idx + 1}: ${q.question}</h4>
                            <p>${q.answer}</p>
                        </div>`;
                    });
                } else {
                    html += `<pre>${JSON.stringify(data.viva, null, 2)}</pre>`;
                }
                $('vivaResult').innerHTML = html;
            } catch(e) {
                alert(e.message);
            } finally {
                btn.disabled = false;
                btn.textContent = 'Generate Questions';
            }
        });
    }

    // Initialize progress tracking on load
    initProgress();
});
