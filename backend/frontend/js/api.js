const API_BASE_URL = 'http://localhost:8000/api';

const api = {
    // Needs
    async createNeed(needData) {
        const response = await fetch(`${API_BASE_URL}/needs/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(needData)
        });
        if (!response.ok) throw new Error('Failed to create need');
        return response.json();
    },
    
    async getNeeds() {
        const response = await fetch(`${API_BASE_URL}/needs/`);
        if (!response.ok) throw new Error('Failed to fetch needs');
        return response.json();
    },
    
    async getUrgentNeeds() {
        const response = await fetch(`${API_BASE_URL}/needs/urgent`);
        if (!response.ok) throw new Error('Failed to fetch urgent needs');
        return response.json();
    },
    
    // Volunteers
    async registerVolunteer(volunteerData) {
        const response = await fetch(`${API_BASE_URL}/volunteers/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(volunteerData)
        });
        if (!response.ok) throw new Error('Failed to register volunteer');
        return response.json();
    },
    
    async getVolunteers() {
        const response = await fetch(`${API_BASE_URL}/volunteers/`);
        if (!response.ok) throw new Error('Failed to fetch volunteers');
        return response.json();
    },
    
    // Assignments
    async getMatches(needId) {
        const response = await fetch(`${API_BASE_URL}/assignments/match?need_id=${needId}&top_k=5`);
        if (!response.ok) throw new Error('Failed to get matches');
        return response.json();
    },
    
    async assignVolunteer(needId, volunteerId) {
        const response = await fetch(`${API_BASE_URL}/assignments/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ need_id: needId, volunteer_id: volunteerId })
        });
        if (!response.ok) throw new Error('Failed to assign volunteer');
        return response.json();
    },
    
    async acceptAssignment(assignmentId) {
        const response = await fetch(`${API_BASE_URL}/assignments/${assignmentId}/accept`, {
            method: 'PUT'
        });
        if (!response.ok) throw new Error('Failed to accept assignment');
        return response.json();
    },
    
    async completeAssignment(assignmentId, notes) {
        const response = await fetch(`${API_BASE_URL}/assignments/${assignmentId}/complete?notes=${encodeURIComponent(notes || '')}`, {
            method: 'PUT'
        });
        if (!response.ok) throw new Error('Failed to complete assignment');
        return response.json();
    },
    
    // Dashboard
    async getDashboardStats() {
        const response = await fetch(`${API_BASE_URL}/dashboard/stats`);
        if (!response.ok) throw new Error('Failed to fetch stats');
        return response.json();
    },
    
    async getHeatmapData() {
        const response = await fetch(`${API_BASE_URL}/dashboard/heatmap-data`);
        if (!response.ok) throw new Error('Failed to fetch heatmap data');
        return response.json();
    }
};