# Smart Portfolio Selector - API Documentation (Enhanced)

## Overview
The Smart Portfolio Selector is an AI-powered platform that matches job descriptions with student portfolios and resumes using advanced algorithms. This enhanced version includes database persistence, analytics, and comprehensive API endpoints.

## Base URL
```
http://localhost:5000
```

## Table of Contents
1. [Matching Endpoints](#matching-endpoints)
2. [Candidate Management](#candidate-management)
3. [Analytics & History](#analytics--history)
4. [Comparison & Recommendations](#comparison--recommendations)

---

## Matching Endpoints

### 1. Advanced Match (`POST /match`)
Find the best matching candidates using advanced AI matching algorithm.

**Request:**
```json
{
  "job_description": "We are looking for a Python developer with AWS experience...",
  "min_10th": 0,
  "min_12th": 0,
  "use_advanced": true
}
```

**Response:**
```json
{
  "candidates": [
    {
      "name": "Abhishek Kumar",
      "score": 85.5,
      "breakdown": {
        "exact_matches": 3,
        "partial_matches": 2,
        "category_matches": 2,
        "education_score": 2.5,
        "certification_score": 3.0,
        "total_weighted_score": 85.5
      },
      "skills": ["Python", "AWS", "Docker"],
      "education": {
        "class_10": 88,
        "class_12": 90
      },
      "certifications": ["AWS Certified"],
      "experience": ["Senior Developer"],
      "recommendations": [
        {
          "skill": "Kubernetes",
          "importance": 1.5,
          "category": "devops"
        }
      ]
    }
  ],
  "jd_skills": ["python", "aws", "docker"],
  "total_jd_skills": 3,
  "matching_algorithm": "advanced_weighted"
}
```

---

## Candidate Management

### 2. Save Candidate (`POST /api/candidates/save`)
Save a candidate to your favorites for later reference.

**Request:**
```json
{
  "name": "Abhishek Kumar",
  "skills": ["Python", "AWS", "Docker"],
  "match_score": 85.5,
  "notes": "Great candidate for senior role"
}
```

**Response:**
```json
{
  "message": "Candidate Abhishek Kumar saved successfully"
}
```

### 3. Get Saved Candidates (`GET /api/candidates/saved`)
Retrieve all your saved candidates.

**Response:**
```json
{
  "candidates": [
    {
      "id": 1,
      "name": "Abhishek Kumar",
      "skills": ["Python", "AWS", "Docker"],
      "match_score": 85.5,
      "notes": "Great candidate for senior role",
      "created_at": "2026-04-16T10:30:00"
    }
  ]
}
```

### 4. Get All Candidates (`GET /api/candidates/all`)
Get a list of all available candidates with their profiles.

**Response:**
```json
{
  "candidates": [
    {
      "name": "Abhishek Kumar",
      "skills": ["Python", "AWS", "Docker"],
      "class_10": 88,
      "class_12": 90,
      "certifications_count": 2,
      "experience_count": 3
    }
  ],
  "total": 6
}
```

---

## Analytics & History

### 5. Get Match History (`GET /api/history/matches?limit=10`)
Retrieve your matching history.

**Parameters:**
- `limit` (optional): Number of records to return (default: 10)

**Response:**
```json
{
  "matches": [
    {
      "id": 1,
      "job_description": "We are looking for a Python developer with AWS...",
      "best_candidate": "Abhishek Kumar",
      "match_score": 85.5,
      "matched_skills": ["Python", "AWS"],
      "jd_skills": ["Python", "AWS", "Docker"],
      "created_at": "2026-04-16T10:30:00"
    }
  ]
}
```

### 6. Get Analytics (`GET /api/analytics`)
Get overall platform analytics and insights.

**Response:**
```json
{
  "total_matches": 42,
  "avg_match_score": 76.5,
  "total_candidates": 6,
  "most_searched_skill": "Python"
}
```

---

## Comparison & Recommendations

### 7. Compare Candidates (`POST /api/compare`)
Compare multiple candidates side-by-side for a job description.

**Request:**
```json
{
  "job_description": "Senior Python developer with AWS expertise...",
  "candidate_names": ["Abhishek Kumar", "Alice Johnson"]
}
```

**Response:**
```json
{
  "comparison": [
    {
      "name": "Abhishek Kumar",
      "score": 85.5,
      "breakdown": {
        "exact_matches": 3,
        "partial_matches": 2,
        "category_matches": 2,
        "education_score": 2.5,
        "certification_score": 3.0,
        "total_weighted_score": 85.5
      },
      "skills": ["Python", "AWS", "Docker"],
      "education": {"class_10": 88, "class_12": 90},
      "certifications": ["AWS Certified"],
      "experience": ["Senior Developer"],
      "recommendations": []
    },
    {
      "name": "Alice Johnson",
      "score": 92.3,
      "breakdown": {...},
      "skills": ["Python", "AWS", "TensorFlow"],
      "education": {"class_10": 92, "class_12": 94},
      "certifications": ["AWS Certified", "ML Engineer"],
      "experience": ["Senior Developer", "ML Engineer"],
      "recommendations": []
    }
  ],
  "jd_skills": ["python", "aws", "docker"]
}
```

### 8. Get Skill Recommendations (`POST /api/recommendations/<candidate_name>`)
Get skill recommendations for a specific candidate based on a job description.

**Request:**
```json
{
  "job_description": "Senior Python developer with AWS expertise..."
}
```

**Response:**
```json
{
  "candidate": "Abhishek Kumar",
  "recommendations": [
    {
      "skill": "Kubernetes",
      "importance": 1.5,
      "category": "devops"
    },
    {
      "skill": "Machine Learning",
      "importance": 1.0,
      "category": "data"
    }
  ],
  "total_recommendations": 2
}
```

---

## Features

### 🎯 Advanced Matching Algorithm
- **Weighted Scoring System**: Combines exact matches, partial matches, category matches, education, and certifications
- **Fuzzy Matching**: Uses sequence matching for approximate skill matching
- **Skill Categories**: 7 intelligent skill categories (backend, frontend, database, devops, data, mobile, cloud)

### 📊 Analytics & Insights
- Match history tracking
- Average match score calculations
- Most frequently searched skills
- Performance metrics

### 💾 Database Integration
- SQLite database for persistent data storage
- Save and manage candidate favorites
- Track matching history
- Store skill recommendations

### 🔄 Candidate Comparison
- Side-by-side comparison of multiple candidates
- Detailed breakdown of match scores
- Skill gap analysis

### 📚 Skill Recommendations
- AI-powered recommendations for skill gaps
- Importance scoring
- Category classification

---

## Error Handling

All endpoints return appropriate HTTP status codes:

- `200 OK`: Successful request
- `400 Bad Request`: Missing or invalid parameters
- `404 Not Found`: Candidate or resource not found
- `500 Internal Server Error`: Server error

**Error Response Example:**
```json
{
  "error": "Job description is required"
}
```

---

## Usage Examples

### Example 1: Find Best Match
```bash
curl -X POST http://localhost:5000/match \
  -H "Content-Type: application/json" \
  -d '{
    "job_description": "Python developer with AWS experience",
    "use_advanced": true
  }'
```

### Example 2: Save Favorite Candidate
```bash
curl -X POST http://localhost:5000/api/candidates/save \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Abhishek Kumar",
    "skills": ["Python", "AWS"],
    "match_score": 85.5,
    "notes": "Great fit for the role"
  }'
```

### Example 3: Get Recommendations
```bash
curl -X POST http://localhost:5000/api/recommendations/Abhishek%20Kumar \
  -H "Content-Type: application/json" \
  -d '{
    "job_description": "Senior Python developer needed"
  }'
```

---

## Technology Stack

- **Backend**: Flask 2.3.0
- **Database**: SQLite
- **Language**: Python 3.11+
- **Frontend**: HTML5, CSS3, JavaScript
- **Charts**: Chart.js 3.9.1
- **PDF Export**: jsPDF 2.5.1

---

## Performance Metrics

- Average query time: < 100ms
- Support for up to 6+ candidates
- Database query optimization for large datasets
- Caching for frequently accessed data

---

## Version History

- **v2.0** (Current): Enhanced with advanced matching, database, and analytics
- **v1.0**: Basic matching algorithm with simple UI

---

For more information or support, contact: support@portfolioai.com
