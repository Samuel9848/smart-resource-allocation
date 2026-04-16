// Load stats on home page
async function loadHomeStats() {
    try {
        const stats = await api.getDashboardStats();
        document.getElementById('openNeeds').textContent = stats.open_needs;
        document.getElementById('activeVolunteers').textContent = stats.active_volunteers;
        document.getElementById('urgentNeeds').textContent = stats.high_urgency_needs;
        
        const needs = await api.getNeeds();
        displayRecentNeeds(needs.slice(0, 4));
    } catch (error) {
        console.error('Error loading stats:', error);
        document.getElementById('openNeeds').textContent = '0';
        document.getElementById('activeVolunteers').textContent = '0';
        document.getElementById('urgentNeeds').textContent = '0';
    }
}

function displayRecentNeeds(needs) {
    const container = document.getElementById('needsList');
    if (!container) return;
    
    if (needs.length === 0) {
        container.innerHTML = '<div class="col-span-2 text-center text-gray-500">No active needs at the moment</div>';
        return;
    }
    
    container.innerHTML = needs.map(need => `
        <div class="border rounded-lg p-4 hover:shadow-lg transition">
            <div class="flex justify-between items-start">
                <h3 class="font-semibold text-lg">${need.title}</h3>
                <span class="px-2 py-1 rounded-full text-xs font-semibold ${getUrgencyClass(need.urgency_score)}">
                    ${Math.round(need.urgency_score)}% urgent
                </span>
            </div>
            <p class="text-gray-600 mt-2">${need.description.substring(0, 100)}...</p>
            <div class="mt-3 flex justify-between items-center">
                <span class="text-sm text-gray-500 capitalize">${need.category}</span>
                <button onclick="location.href='volunteer.html'" class="text-blue-600 text-sm hover:underline">
                    Volunteer →
                </button>
            </div>
        </div>
    `).join('');
}

function getUrgencyClass(score) {
    if (score >= 80) return 'bg-red-100 text-red-800';
    if (score >= 60) return 'bg-orange-100 text-orange-800';
    if (score >= 40) return 'bg-yellow-100 text-yellow-800';
    return 'bg-green-100 text-green-800';
}

function showNeedForm() {
    document.getElementById('needModal').classList.remove('hidden');
}

function closeModal() {
    document.getElementById('needModal').classList.add('hidden');
}

document.getElementById('needForm')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const severity = document.getElementById('needSeverity').value;
    
    // Simple geocoding (in production, use proper geocoding API)
    const address = document.getElementById('needAddress').value;
    
    const needData = {
        title: document.getElementById('needTitle').value,
        description: document.getElementById('needDesc').value,
        category: document.getElementById('needCategory').value,
        lat: 0, // Would need geocoding
        lon: 0,
        address: address,
        severity: parseInt(severity),
        population_affected: 0,
        time_sensitivity: 7,
        resource_gap: 5,
        volunteer_count_needed: 1
    };
    
    try {
        await api.createNeed(needData);
        alert('Need reported successfully!');
        closeModal();
        loadHomeStats();
    } catch (error) {
        alert('Error reporting need: ' + error.message);
    }
});

document.getElementById('needSeverity')?.addEventListener('input', (e) => {
    document.getElementById('severityValue').textContent = e.target.value;
});

// Load stats when page loads
if (document.getElementById('openNeeds')) {
    loadHomeStats();
}