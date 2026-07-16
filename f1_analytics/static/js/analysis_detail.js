document.addEventListener('DOMContentLoaded', async function () {
    const configEl = document.getElementById('analysis-data');
    if (!configEl) return;

    const config = JSON.parse(configEl.textContent);

    const container = document.getElementById('chartsContainer');
    const sessionKey = config.sessionKey;
    const driver1Num = config.driver1Num;
    const driver2Num = config.driver2Num;
    const driver1Acronym = config.driver1Acronym;
    const driver2Acronym = config.driver2Acronym;
    const lapNumber1 = config.lapNumber1;
    const lapNumber2 = config.lapNumber2;
    const existingAnnotations = config.annotations;
    const currentUsername = config.currentUsername;
    const analysisId = config.analysisId;

    // Helper to format time in m:ss.SSS format
    function formatTime(sec) {
        if (sec === null || sec === undefined || isNaN(sec)) return '--:--.---';
        const m = Math.floor(sec / 60);
        const s = Math.floor(sec % 60);
        const ms = Math.round((sec % 1) * 1000);
        return `${m}:${s.toString().padStart(2, '0')}.${ms.toString().padStart(3, '0')}`;
    }

    try {
        // Fetch telemetry data for both drivers
        const response = await fetch(`/api/telemetry/${sessionKey}/${driver1Num}/${lapNumber1}/${driver2Num}/${lapNumber2}`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const telemetry = await response.json();

        const driver1Data = telemetry.driver_1.data;
        const driver2Data = telemetry.driver_2.data;

        // Convert absolute timestamps to elapsed seconds from each driver's lap start
        function toElapsed(dates, t0) {
            return dates.map(d => {
                if (!d) return null;
                return (new Date(d).getTime() - t0) / 1000;
            });
        }

        // Each driver's first data point becomes t=0
        const d1Dates = driver1Data.date || [];
        const d2Dates = driver2Data.date || [];
        const d1T0 = d1Dates.length ? new Date(d1Dates[0]).getTime() : 0;
        const d2T0 = d2Dates.length ? new Date(d2Dates[0]).getTime() : 0;
        const d1Elapsed = toElapsed(d1Dates, d1T0);
        const d2Elapsed = toElapsed(d2Dates, d2T0);

        // Pre-format elapsed times in m:ss.SSS for hover pop-ups
        const d1FormattedTime = d1Elapsed.map(sec => formatTime(sec));
        const d2FormattedTime = d2Elapsed.map(sec => formatTime(sec));

        // --- Speed subplot (top) ---
        const speedTrace1 = {
            x: d1Elapsed,
            y: driver1Data.speed,
            text: d1FormattedTime,
            name: `${driver1Acronym}`,
            mode: 'lines',
            line: { color: '#EF4444', width: 2 },
            hovertemplate: '%{y} km/h at %{text}<extra>' + driver1Acronym + '</extra>',
            yaxis: 'y1'
        };

        const speedTrace2 = {
            x: d2Elapsed,
            y: driver2Data.speed,
            text: d2FormattedTime,
            name: `${driver2Acronym}`,
            mode: 'lines',
            line: { color: '#3B82F6', width: 2 },
            hovertemplate: '%{y} km/h at %{text}<extra>' + driver2Acronym + '</extra>',
            yaxis: 'y1'
        };

        // --- Throttle subplot (middle) ---
        const throttleTrace1 = {
            x: d1Elapsed,
            y: driver1Data.throttle,
            text: d1FormattedTime,
            name: `${driver1Acronym} - Throttle`,
            mode: 'lines',
            line: { color: '#EF4444', width: 2 },
            hovertemplate: '%{y}% at %{text}<extra>' + driver1Acronym + ' Throttle</extra>',
            yaxis: 'y2'
        };

        const throttleTrace2 = {
            x: d2Elapsed,
            y: driver2Data.throttle,
            text: d2FormattedTime,
            name: `${driver2Acronym} - Throttle`,
            mode: 'lines',
            line: { color: '#3B82F6', width: 2 },
            hovertemplate: '%{y}% at %{text}<extra>' + driver2Acronym + ' Throttle</extra>',
            yaxis: 'y2'
        };

        // --- Brake subplot (bottom) ---
        const brakeTrace1 = {
            x: d1Elapsed,
            y: driver1Data.brake,
            text: d1FormattedTime,
            name: `${driver1Acronym} - Brake`,
            mode: 'lines',
            line: { color: '#EF4444', width: 2 },
            hovertemplate: '%{y}% at %{text}<extra>' + driver1Acronym + ' Brake</extra>',
            yaxis: 'y3'
        };

        const brakeTrace2 = {
            x: d2Elapsed,
            y: driver2Data.brake,
            text: d2FormattedTime,
            name: `${driver2Acronym} - Brake`,
            mode: 'lines',
            line: { color: '#3B82F6', width: 2 },
            hovertemplate: '%{y}% at %{text}<extra>' + driver2Acronym + ' Brake</extra>',
            yaxis: 'y3'
        };

        const data = [
            speedTrace1, speedTrace2,
            throttleTrace1, throttleTrace2,
            brakeTrace1, brakeTrace2
        ];

        const layout = {
            title: 'F1 Telemetry Comparison',
            height: 800,
            showlegend: false,
            hovermode: 'x unified',
            template: 'plotly_dark',
            xaxis: { title: 'Time', domain: [0, 1], anchor: 'y3' },
            yaxis: {
                title: { text: 'Speed (km/h)', font: { color: '#F3F4F6', size: 13 }, standoff: 10 },
                domain: [0.68, 1]
            },
            yaxis2: {
                title: { text: 'Throttle (%)', font: { color: '#F3F4F6', size: 13 }, standoff: 10 },
                domain: [0.36, 0.64], anchor: 'x'
            },
            yaxis3: {
                title: { text: 'Brake (%)', font: { color: '#F3F4F6', size: 13 }, standoff: 10 },
                domain: [0.0, 0.32], anchor: 'x'
            },
            margin: { t: 20, l: 60, r: 30, b: 40 },
            plot_bgcolor: '#111827',
            paper_bgcolor: '#1F2937',
            font: { color: '#F3F4F6' },
            shapes: [{
                type: 'line',
                xref: 'x',
                yref: 'paper',
                x0: 0,
                y0: 0,
                x1: 0,
                y1: 1,
                line: {
                    color: '#F59E0B',
                    width: 2,
                    dash: 'solid'
                }
            }]
        };

        // Prepare shapes for existing annotations (dashed lines)
        const annotationShapes = existingAnnotations.map(ann => ({
            type: 'line',
            xref: 'x',
            yref: 'paper',
            x0: ann.timestamp,
            y0: 0,
            x1: ann.timestamp,
            y1: 1,
            line: {
                color: '#9CA3AF',
                width: 1.5,
                dash: 'dash'
            }
        }));

        function getLayoutShapes(replayTime) {
            const replayShape = {
                type: 'line',
                xref: 'x',
                yref: 'paper',
                x0: replayTime,
                y0: 0,
                x1: replayTime,
                y1: 1,
                line: {
                    color: '#F59E0B',
                    width: 2,
                    dash: 'solid'
                }
            };
            return [replayShape, ...annotationShapes];
        }

        // Apply initial layout shapes
        layout.shapes = getLayoutShapes(0);

        container.innerHTML = '';
        Plotly.newPlot('chartsContainer', data, layout, { responsive: true, displayModeBar: false });

        // --- Replay Controls Logic ---
        const replayControls = document.getElementById('replayControls');
        const playPauseBtn = document.getElementById('playPauseBtn');
        const playIcon = document.getElementById('playIcon');
        const pauseIcon = document.getElementById('pauseIcon');
        const playPauseText = document.getElementById('playPauseText');
        const replaySlider = document.getElementById('replaySlider');
        const currentTimeLabel = document.getElementById('currentTimeLabel');
        const maxTimeLabel = document.getElementById('maxTimeLabel');

        const maxDuration = Math.max(
            d1Elapsed.length ? d1Elapsed[d1Elapsed.length - 1] : 0,
            d2Elapsed.length ? d2Elapsed[d2Elapsed.length - 1] : 0
        );

        // Configure minutes:seconds ticks on x-axis
        const ticksCount = 10;
        const tickvals = [];
        const ticktext = [];
        for (let i = 0; i <= ticksCount; i++) {
            const val = (maxDuration / ticksCount) * i;
            tickvals.push(val);
            ticktext.push(formatTime(val));
        }

        // Apply dynamic ticks to x-axis
        Plotly.relayout('chartsContainer', {
            'xaxis.tickvals': tickvals,
            'xaxis.ticktext': ticktext
        });

        replaySlider.max = maxDuration;
        maxTimeLabel.textContent = formatTime(maxDuration);
        replayControls.classList.remove('opacity-50', 'pointer-events-none');

        let currentTimestamp = 0;
        let playbackInterval = null;

        function updateReplay(timestamp, triggerSliderUpdate = true) {
            currentTimestamp = Math.max(0, Math.min(timestamp, maxDuration));

            currentTimeLabel.textContent = formatTime(currentTimestamp);
            if (triggerSliderUpdate) {
                replaySlider.value = currentTimestamp;
            }

            const update = {
                shapes: getLayoutShapes(currentTimestamp)
            };
            Plotly.relayout('chartsContainer', update);

            // Update active annotation banner
            updateActiveAnnotation(currentTimestamp);
        }

        function play() {
            if (playbackInterval) return;

            if (currentTimestamp >= maxDuration) {
                updateReplay(0);
            }

            const step = 0.05; // seconds to advance per tick
            const intervalTime = 50; // milliseconds per tick (real-time: 50ms interval advances 0.05s)

            playbackInterval = setInterval(() => {
                let nextTime = currentTimestamp + step;
                if (nextTime >= maxDuration) {
                    updateReplay(maxDuration);
                    pause();
                } else {
                    updateReplay(nextTime);
                }
            }, intervalTime);

            // Transition button styles & text to Pause state
            playIcon.classList.add('hidden');
            pauseIcon.classList.remove('hidden');
            playPauseText.textContent = 'Pause';
            playPauseBtn.classList.remove('bg-green-600', 'hover:bg-green-700');
            playPauseBtn.classList.add('bg-amber-600', 'hover:bg-amber-700');
        }

        function pause() {
            if (playbackInterval) {
                clearInterval(playbackInterval);
                playbackInterval = null;
            }
            // Transition button styles & text to Play state
            pauseIcon.classList.add('hidden');
            playIcon.classList.remove('hidden');
            playPauseText.textContent = 'Play';
            playPauseBtn.classList.remove('bg-amber-600', 'hover:bg-amber-700');
            playPauseBtn.classList.add('bg-green-600', 'hover:bg-green-700');
        }

        playPauseBtn.addEventListener('click', () => {
            if (playbackInterval) {
                pause();
            } else {
                play();
            }
        });

        replaySlider.addEventListener('input', (e) => {
            pause();
            updateReplay(parseFloat(e.target.value), false);
        });

        // --- Modal & Annotation Creation Logic ---
        const addAnnotationBtn = document.getElementById('addAnnotationBtn');
        const annotationModal = document.getElementById('annotationModal');
        const closeModalBtn = document.getElementById('closeModalBtn');
        const annotationForm = document.getElementById('annotationForm');
        const modalTitle = document.getElementById('modalTitle');
        const modalTimestamp = document.getElementById('modalTimestamp');
        const modalTimestampInput = document.getElementById('modalTimestampInput');
        const noteTextarea = document.getElementById('noteText');

        let editingAnnotationId = null;

        // Helper to get CSRF token
        function getCookie(name) {
            let cookieValue = null;
            if (document.cookie && document.cookie !== '') {
                const cookies = document.cookie.split(';');
                for (let i = 0; i < cookies.length; i++) {
                    const cookie = cookies[i].trim();
                    if (cookie.substring(0, name.length + 1) === (name + '=')) {
                        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                        break;
                    }
                }
            }
            return cookieValue;
        }

        // Rebuild Plotly shapes from local annotations list
        function rebuildAnnotationShapes() {
            annotationShapes.length = 0;
            existingAnnotations.forEach(ann => {
                annotationShapes.push({
                    type: 'line',
                    xref: 'x',
                    yref: 'paper',
                    x0: ann.timestamp,
                    y0: 0,
                    x1: ann.timestamp,
                    y1: 1,
                    line: {
                        color: '#9CA3AF',
                        width: 1.5,
                        dash: 'dash'
                    }
                });
            });
        }

        // Open modal for creation
        if (addAnnotationBtn) {
            addAnnotationBtn.addEventListener('click', () => {
                pause(); // Pause playback when adding note
                editingAnnotationId = null;
                modalTitle.childNodes[0].textContent = "Add Note at ";

                modalTimestamp.textContent = formatTime(currentTimestamp);
                modalTimestampInput.value = currentTimestamp.toFixed(2);

                annotationModal.classList.remove('hidden');
                noteTextarea.focus();
            });
        }

        // Close modal helper
        function hideModal() {
            annotationModal.classList.add('hidden');
            noteTextarea.value = '';
            editingAnnotationId = null;
        }

        closeModalBtn.addEventListener('click', hideModal);

        // Click outside modal to close
        annotationModal.addEventListener('click', (e) => {
            if (e.target === annotationModal) {
                hideModal();
            }
        });

        // ESC key to close
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && !annotationModal.classList.contains('hidden')) {
                hideModal();
            }
        });

        // Current active annotation instance
        let currentActiveAnn = null;

        // Helper to update active annotation box
        function updateActiveAnnotation(timestamp) {
            const activeBox = document.getElementById('activeAnnotationBox');
            const activeTime = document.getElementById('activeAnnotationTime');
            const activeText = document.getElementById('activeAnnotationText');
            const activeActions = document.getElementById('activeAnnotationActions');

            let activeAnn = null;
            for (let i = 0; i < existingAnnotations.length; i++) {
                if (existingAnnotations[i].timestamp <= timestamp) {
                    activeAnn = existingAnnotations[i];
                } else {
                    break;
                }
            }

            currentActiveAnn = activeAnn;

            if (activeAnn) {
                activeTime.textContent = formatTime(activeAnn.timestamp);
                activeText.textContent = activeAnn.note_text;
                activeBox.classList.remove('opacity-40');

                // Show Edit/Delete only if logged-in user is the creator
                if (activeAnn.created_by === currentUsername) {
                    activeActions.classList.remove('hidden');
                } else {
                    activeActions.classList.add('hidden');
                }
            } else {
                activeTime.textContent = '--:--.---';
                activeText.textContent = 'No annotation at this point in the lap.';
                activeActions.classList.add('hidden');
                activeBox.classList.add('opacity-40');
            }
        }

        // Set initial state of the active annotation box
        updateActiveAnnotation(0);

        // Edit active annotation action
        const editAnnotationBtn = document.getElementById('editAnnotationBtn');
        if (editAnnotationBtn) {
            editAnnotationBtn.addEventListener('click', () => {
                if (!currentActiveAnn) return;
                pause();

                editingAnnotationId = currentActiveAnn.id;
                modalTitle.childNodes[0].textContent = "Edit Note at ";

                modalTimestamp.textContent = formatTime(currentActiveAnn.timestamp);
                modalTimestampInput.value = currentActiveAnn.timestamp.toFixed(2);
                noteTextarea.value = currentActiveAnn.note_text;

                annotationModal.classList.remove('hidden');
                noteTextarea.focus();
            });
        }

        // Delete active annotation action
        const deleteAnnotationBtn = document.getElementById('deleteAnnotationBtn');
        if (deleteAnnotationBtn) {
            deleteAnnotationBtn.addEventListener('click', async () => {
                if (!currentActiveAnn) return;
                pause();

                if (!confirm("Are you sure you want to delete this annotation?")) {
                    return;
                }

                try {
                    const response = await fetch(`/api/annotations/${currentActiveAnn.id}`, {
                        method: 'DELETE',
                        headers: {
                            'X-CSRFToken': getCookie('csrftoken')
                        }
                    });

                    if (!response.ok) {
                        throw new Error('Failed to delete annotation');
                    }

                    // Remove from local list
                    const idx = existingAnnotations.findIndex(a => a.id === currentActiveAnn.id);
                    if (idx !== -1) {
                        existingAnnotations.splice(idx, 1);
                    }

                    // Rebuild and update shapes
                    rebuildAnnotationShapes();
                    updateReplay(currentTimestamp);

                } catch (err) {
                    console.error(err);
                    alert('Error deleting annotation: ' + err.message);
                }
            });
        }

        // Form submit (handles both Create and Edit)
        annotationForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const timestampVal = parseFloat(modalTimestampInput.value);
            const textVal = noteTextarea.value.trim();

            if (!textVal) return;

            try {
                let response;
                if (editingAnnotationId) {
                    // PUT / UPDATE mode
                    response = await fetch(`/api/annotations/${editingAnnotationId}`, {
                        method: 'PUT',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken')
                        },
                        body: JSON.stringify({
                            note_text: textVal
                        })
                    });
                } else {
                    // POST / CREATE mode
                    response = await fetch('/api/annotations', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken')
                        },
                        body: JSON.stringify({
                            analysis_id: analysisId,
                            timestamp: timestampVal,
                            note_text: textVal
                        })
                    });
                }

                if (!response.ok) {
                    throw new Error('Failed to save annotation');
                }

                const savedAnn = await response.json();

                if (editingAnnotationId) {
                    // Update note text in local list
                    const idx = existingAnnotations.findIndex(a => a.id === savedAnn.id);
                    if (idx !== -1) {
                        existingAnnotations[idx].note_text = savedAnn.note_text;
                    }
                } else {
                    // Add new note to local list
                    existingAnnotations.push(savedAnn);
                    existingAnnotations.sort((a, b) => a.timestamp - b.timestamp);
                }

                // Rebuild and update
                rebuildAnnotationShapes();
                updateReplay(currentTimestamp);

                // Hide modal
                hideModal();

            } catch (err) {
                console.error(err);
                alert('Error saving annotation: ' + err.message);
            }
        });

        // --- Comment Submission Logic ---
        const commentForm = document.getElementById('commentForm');
        const commentText = document.getElementById('commentText');
        const commentsFeed = document.getElementById('commentsFeed');

        if (commentForm) {
            commentForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const textVal = commentText.value.trim();
                if (!textVal) return;

                try {
                    const response = await fetch('/api/comments', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken')
                        },
                        body: JSON.stringify({
                            analysis_id: analysisId,
                            text: textVal
                        })
                    });

                    if (!response.ok) {
                        throw new Error('Failed to post comment');
                    }

                    const comment = await response.json();

                    // Clear textarea
                    commentText.value = '';

                    // Remove empty message if exists
                    const noCommentsMsg = document.getElementById('noCommentsMsg');
                    if (noCommentsMsg) {
                        noCommentsMsg.remove();
                    }

                    // Dynamically prepend new comment (newest first!)
                    const commentEl = document.createElement('div');
                    commentEl.className = 'p-4 bg-gray-900 border border-gray-800 rounded';
                    commentEl.innerHTML = `
                        <div class="flex justify-between items-center mb-2">
                            <span class="font-semibold text-blue-400 comment-username"></span>
                            <span class="text-xs text-gray-500 comment-date"></span>
                        </div>
                        <p class="text-gray-300 comment-text"></p>
                    `;
                    commentEl.querySelector('.comment-username').textContent = comment.username;
                    commentEl.querySelector('.comment-date').textContent = comment.created_at;
                    commentEl.querySelector('.comment-text').textContent = comment.text;
                    commentsFeed.insertBefore(commentEl, commentsFeed.firstChild);

                } catch (err) {
                    console.error(err);
                    alert('Error posting comment: ' + err.message);
                }
            });
        }

    } catch (error) {
        console.error('Error fetching telemetry:', error);
        container.innerHTML = '<p class="text-red-500">Error loading telemetry data. Please try again.</p>';
    }
});
