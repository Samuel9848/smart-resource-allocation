-- Create database
CREATE DATABASE resource_db;

-- Connect to database
\c resource_db;

-- Enable PostGIS extension for geospatial queries
CREATE EXTENSION IF NOT EXISTS postgis;

-- Create tables
CREATE TABLE organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    email VARCHAR(200) UNIQUE NOT NULL,
    phone VARCHAR(15),
    address TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE needs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID REFERENCES organizations(id),
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    category VARCHAR(50) NOT NULL,
    lat DOUBLE PRECISION NOT NULL,
    lon DOUBLE PRECISION NOT NULL,
    address TEXT,
    urgency_score DOUBLE PRECISION DEFAULT 0,
    severity INTEGER DEFAULT 5,
    population_affected INTEGER DEFAULT 0,
    time_sensitivity INTEGER DEFAULT 5,
    resource_gap INTEGER DEFAULT 5,
    reported_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_escalated_at TIMESTAMP WITH TIME ZONE,
    status VARCHAR(50) DEFAULT 'open',
    volunteer_count_needed INTEGER DEFAULT 1,
    volunteer_count_assigned INTEGER DEFAULT 0,
    
    -- Create spatial index
    location GEOMETRY(POINT, 4326) GENERATED ALWAYS AS (ST_SetSRID(ST_MakePoint(lon, lat), 4326)) STORED
);

CREATE INDEX idx_needs_status ON needs(status);
CREATE INDEX idx_needs_urgency ON needs(urgency_score DESC);
CREATE INDEX idx_needs_location ON needs USING GIST(location);

CREATE TABLE volunteers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID REFERENCES organizations(id),
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(15) UNIQUE NOT NULL,
    email VARCHAR(200),
    lat DOUBLE PRECISION,
    lon DOUBLE PRECISION,
    max_travel_km DOUBLE PRECISION DEFAULT 10,
    skills JSONB DEFAULT '[]',
    languages JSONB DEFAULT '[]',
    availability JSONB DEFAULT '{}',
    avg_rating DOUBLE PRECISION DEFAULT 0,
    total_hours INTEGER DEFAULT 0,
    total_tasks INTEGER DEFAULT 0,
    verified BOOLEAN DEFAULT FALSE,
    active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    location GEOMETRY(POINT, 4326) GENERATED ALWAYS AS (ST_SetSRID(ST_MakePoint(lon, lat), 4326)) STORED
);

CREATE INDEX idx_volunteers_active ON volunteers(active, verified);
CREATE INDEX idx_volunteers_location ON volunteers USING GIST(location);

CREATE TABLE assignments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    need_id UUID REFERENCES needs(id),
    volunteer_id UUID REFERENCES volunteers(id),
    match_score DOUBLE PRECISION DEFAULT 0,
    assigned_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    accepted_at TIMESTAMP WITH TIME ZONE,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    verified_at TIMESTAMP WITH TIME ZONE,
    status VARCHAR(50) DEFAULT 'pending_accept',
    photo_evidence_url TEXT,
    volunteer_notes TEXT,
    rating_given INTEGER
);

CREATE INDEX idx_assignments_volunteer ON assignments(volunteer_id);
CREATE INDEX idx_assignments_need ON assignments(need_id);
CREATE INDEX idx_assignments_status ON assignments(status);

-- Insert default organization
INSERT INTO organizations (id, name, email, phone) VALUES 
    (gen_random_uuid(), 'Community Support NGO', 'admin@community.org', '+1234567890');