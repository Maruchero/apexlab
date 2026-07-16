const API_BASE = '/api/';

const titleInput = document.getElementById('title');
let titleManuallyEdited = false;

titleInput.addEventListener('input', () => {
    titleManuallyEdited = true;
});

// Custom Dropdown UI Framework
function populateCustomDropdown(id, items, renderOptionFn, onSelect) {
    const btn = document.getElementById(`${id}-btn`);
    const optionsContainer = document.getElementById(`${id}-options`);
    const hiddenInput = document.getElementById(id);
    const selectedText = document.getElementById(`${id}-selected-text`);
    const wrapper = document.getElementById(`${id}-wrapper`);

    // Reset container
    optionsContainer.innerHTML = '';
    
    if (items.length === 0) {
        btn.disabled = true;
        btn.classList.add('cursor-not-allowed', 'opacity-50');
        return;
    }
    
    btn.disabled = false;
    btn.classList.remove('cursor-not-allowed', 'opacity-50');

    // Make sure old click listeners on button don't stack up
    btn.onclick = (e) => {
        e.preventDefault();
        // Close all other dropdowns
        document.querySelectorAll('.custom-select-wrapper .absolute').forEach(el => {
            if (el !== optionsContainer) el.classList.add('hidden');
        });
        optionsContainer.classList.toggle('hidden');
    };

    items.forEach(item => {
        const optionEl = document.createElement('div');
        optionEl.className = 'px-4 py-2 hover:bg-gray-800 cursor-pointer flex items-center space-x-3 text-gray-200 transition-colors border-b border-gray-800 last:border-0';
        optionEl.innerHTML = renderOptionFn(item);
        
        optionEl.addEventListener('click', () => {
            hiddenInput.value = item.value;
            // Dataset properties for auto-title access
            if (item.raw) {
                hiddenInput.dataset.raw = JSON.stringify(item.raw);
            }
            selectedText.innerHTML = renderOptionFn(item);
            optionsContainer.classList.add('hidden');
            
            // Dispatch change event on the hidden input to trigger cascades
            hiddenInput.dispatchEvent(new Event('change'));
            
            if (onSelect) onSelect(item);
        });
        optionsContainer.appendChild(optionEl);
    });
}

// Close dropdowns on outside click
document.addEventListener('click', (e) => {
    if (!e.target.closest('.custom-select-wrapper')) {
        document.querySelectorAll('.custom-select-wrapper .absolute').forEach(el => {
            el.classList.add('hidden');
        });
    }
});

function resetDropdown(id, defaultText) {
    const btn = document.getElementById(`${id}-btn`);
    const selectedText = document.getElementById(`${id}-selected-text`);
    const optionsContainer = document.getElementById(`${id}-options`);
    const hiddenInput = document.getElementById(id);
    
    if (btn) {
        btn.disabled = true;
        btn.classList.add('cursor-not-allowed', 'opacity-50');
        selectedText.textContent = `-- ${defaultText} --`;
        optionsContainer.innerHTML = '';
        hiddenInput.value = '';
        hiddenInput.removeAttribute('data-raw');
    }
}

function generateAutoTitle() {
    if (titleManuallyEdited) return;

    const meetingInput = document.getElementById('meeting');
    const sessionInput = document.getElementById('session');
    const d1Input = document.getElementById('driver1');
    const d2Input = document.getElementById('driver2');
    const lap1Input = document.getElementById('lap1');
    const lap2Input = document.getElementById('lap2');

    if (meetingInput.value && sessionInput.value && d1Input.value && d2Input.value && lap1Input.value && lap2Input.value) {
        try {
            const meetingRaw = JSON.parse(meetingInput.dataset.raw);
            const sessionRaw = JSON.parse(sessionInput.dataset.raw);
            const d1Raw = JSON.parse(d1Input.dataset.raw);
            const d2Raw = JSON.parse(d2Input.dataset.raw);

            const meetingText = meetingRaw.meeting_name;
            const sessionText = sessionRaw.session_name;
            const d1Acr = d1Raw.name_acronym || `#${d1Raw.driver_number}`;
            const d2Acr = d2Raw.name_acronym || `#${d2Raw.driver_number}`;

            titleInput.value = `${d1Acr} (L${lap1Input.value}) vs ${d2Acr} (L${lap2Input.value}) - ${meetingText} ${sessionText}`;
        } catch(e) {
            console.error("Auto title generation failed:", e);
        }
    }
}

document.getElementById('lap1').addEventListener('input', generateAutoTitle);
document.getElementById('lap2').addEventListener('input', generateAutoTitle);

// -- Laps Fetching Logic --
async function fetchLaps(sessionKey, driverNumber, containerEl, listEl, inputEl) {
    listEl.innerHTML = '<div class="p-4 text-center text-gray-500">Loading laps...</div>';
    containerEl.classList.remove('hidden');
    inputEl.value = ''; // reset

    try {
        const res = await fetch(API_BASE + `laps/${sessionKey}/${driverNumber}`);
        if (!res.ok) throw new Error("Failed to fetch laps");
        const laps = await res.json();
        
        listEl.innerHTML = '';
        if (laps.length === 0) {
            listEl.innerHTML = '<div class="p-4 text-center text-gray-500">No laps found.</div>';
            return;
        }

        laps.forEach(lap => {
            const div = document.createElement('div');
            div.className = 'lap-item p-3 hover:bg-gray-800 cursor-pointer transition-colors duration-150 flex items-center justify-between group border-b border-gray-800 last:border-b-0 border-l-4';
            div.style.borderLeftColor = 'transparent';
            
            const formatTime = (sec) => {
                if (!sec) return '--.---';
                return sec.toFixed(3);
            };

            const formatMinSec = (sec) => {
                if (!sec) return '-:--.---';
                const m = Math.floor(sec / 60);
                const s = (sec % 60).toFixed(3).padStart(6, '0');
                return `${m}:${s}`;
            };

            const getSectorColorClass = (segments) => {
                if (!segments || segments.length === 0) return 'text-gray-500';
                if (segments.includes(2051)) return 'text-purple-400 font-bold';
                if (segments.includes(2049)) return 'text-green-400 font-semibold';
                if (segments.includes(2048)) return 'text-yellow-400';
                if (segments.includes(2064)) return 'text-blue-400';
                return 'text-gray-400';
            };

            const s1Color = getSectorColorClass(lap.segments_sector_1);
            const s2Color = getSectorColorClass(lap.segments_sector_2);
            const s3Color = getSectorColorClass(lap.segments_sector_3);

            const durationStr = formatMinSec(lap.lap_duration);
            const isPitStr = lap.is_pit_out_lap ? '<span class="text-xs bg-blue-900/50 text-blue-300 px-1.5 py-0.5 rounded border border-blue-700/50 ml-2">OUT</span>' : '';

            div.innerHTML = `
                <div class="flex items-center space-x-3">
                    <span class="w-8 text-center font-bold text-gray-300 bg-gray-800 rounded py-1 border border-gray-700 group-hover:bg-blue-900 group-hover:border-blue-700 transition-colors">L${lap.lap_number}</span>
                    <span class="font-mono text-gray-200 text-sm font-semibold">${durationStr}</span>
                    ${isPitStr}
                </div>
                <div class="flex space-x-3 text-xs font-mono">
                    <span class="${s1Color} w-12 text-right" title="Sector 1">${formatTime(lap.duration_sector_1)}</span>
                    <span class="${s2Color} w-12 text-right" title="Sector 2">${formatTime(lap.duration_sector_2)}</span>
                    <span class="${s3Color} w-12 text-right" title="Sector 3">${formatTime(lap.duration_sector_3)}</span>
                </div>
            `;

            div.addEventListener('click', () => {
                Array.from(listEl.children).forEach(child => {
                    child.classList.remove('bg-blue-900/30');
                    child.style.borderLeftColor = 'transparent';
                });
                div.classList.add('bg-blue-900/30');
                div.style.borderLeftColor = '#3b82f6';
                
                inputEl.value = lap.lap_number;
                inputEl.dispatchEvent(new Event('input')); // trigger auto title
            });
            
            listEl.appendChild(div);
        });
    } catch (e) {
        console.error(e);
        listEl.innerHTML = '<div class="p-4 text-center text-red-500">Error loading laps.</div>';
    }
}

// -- Fetch and Populate Logic --

async function loadYears() {
    try {
        const response = await fetch(API_BASE + 'years');
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const years = await response.json();
        
        const items = years.map(year => ({
            value: year,
            raw: { year: year }
        }));
        
        populateCustomDropdown('year', items, (item) => `<span>${item.value}</span>`);
    } catch (error) {
        console.error('Error loading years:', error);
    }
}

document.getElementById('year').addEventListener('change', async function() {
    const year = this.value;
    
    // Cascading reset
    resetDropdown('meeting', 'Select a meeting');
    resetDropdown('session', 'Select a session');
    resetDropdown('driver1', 'Select driver 1');
    resetDropdown('driver2', 'Select driver 2');

    if (!year) return;
    
    try {
        const response = await fetch(API_BASE + `meetings/${year}`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const meetings = await response.json();
        
        const items = meetings.map(m => ({
            value: m.meeting_key,
            raw: m
        }));

        populateCustomDropdown('meeting', items, (item) => {
            const flagHtml = item.raw.country_flag 
                ? `<img src="${item.raw.country_flag}" class="w-6 h-4 object-cover rounded border border-gray-700 flex-shrink-0" alt="Flag">` 
                : `<div class="w-6 h-4 bg-gray-700 rounded"></div>`;
            return `
                ${flagHtml}
                <span class="truncate">${item.raw.meeting_name} <span class="text-gray-400 text-sm">(${item.raw.circuit_short_name})</span></span>
            `;
        });
    } catch (error) {
        console.error('Error loading meetings:', error);
    }
});

document.getElementById('meeting').addEventListener('change', async function() {
    const meeting_key = this.value;
    
    // Cascading reset
    resetDropdown('session', 'Select a session');
    resetDropdown('driver1', 'Select driver 1');
    resetDropdown('driver2', 'Select driver 2');

    if (!meeting_key) return;
    
    try {
        const response = await fetch(API_BASE + `sessions/${meeting_key}`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const sessions = await response.json();
        
        const items = sessions.map(s => ({
            value: s.session_key,
            raw: s
        }));
        
        populateCustomDropdown('session', items, (item) => `<span>${item.raw.session_name}</span>`);
    } catch (error) {
        console.error('Error loading sessions:', error);
    }
});

document.getElementById('session').addEventListener('change', async function() {
    const session_key = this.value;
    document.getElementById('session_key').value = session_key;
    
    // Cascading reset
    resetDropdown('driver1', 'Select driver 1');
    resetDropdown('driver2', 'Select driver 2');

    if (!session_key) return;
    
    try {
        const response = await fetch(API_BASE + `drivers/${session_key}`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const drivers = await response.json();
        
        const items = drivers.map(d => ({
            value: d.driver_number,
            raw: d
        }));
        
        const renderDriver = (item) => {
            const headshotHtml = item.raw.headshot_url 
                ? `<img src="${item.raw.headshot_url}" class="w-8 h-8 rounded-full object-cover border-2 border-gray-700 bg-gray-100 flex-shrink-0">`
                : `<div class="w-8 h-8 rounded-full bg-gray-700 flex flex-shrink-0 items-center justify-center text-xs font-bold text-gray-400">#${item.raw.driver_number}</div>`;
            
            const colorHex = item.raw.team_colour ? `#${item.raw.team_colour}` : '#9CA3AF';
            
            return `
                ${headshotHtml}
                <div class="flex items-center space-x-2 truncate">
                    <span class="w-3 h-3 rounded-full flex-shrink-0 border border-gray-600" style="background-color: ${colorHex}"></span>
                    <span class="font-bold w-8 flex-shrink-0">#${item.raw.driver_number}</span>
                    <span class="truncate">${item.raw.first_name} ${item.raw.last_name}</span>
                </div>
            `;
        };

        populateCustomDropdown('driver1', items, renderDriver, (item) => {
            fetchLaps(session_key, item.value, document.getElementById('lapsContainer1'), document.getElementById('lapsList1'), document.getElementById('lap1'));
        });
        populateCustomDropdown('driver2', items, renderDriver, (item) => {
            fetchLaps(session_key, item.value, document.getElementById('lapsContainer2'), document.getElementById('lapsList2'), document.getElementById('lap2'));
        });

    } catch (error) {
        console.error('Error loading drivers:', error);
    }
});

// Init
loadYears();
