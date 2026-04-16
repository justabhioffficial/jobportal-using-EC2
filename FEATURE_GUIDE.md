# Quick Start Guide - Enhanced Features v2.0

## 🎯 Welcome to Smart Portfolio Selector v2.0!

Your project has been upgraded with powerful new features. Here's how to use them:

---

## 🚀 Getting Started

### 1. **Start the Application**
```bash
cd "Cloud Project final\Cloud Project"
python app.py
```

The app will display:
```
🎯 Smart Portfolio Selector - ENHANCED
✨ Server running at: http://localhost:5000
📊 Features:
   • Advanced AI Matching Algorithm with Weighted Scoring
   • Database Persistence (SQLite)
   • Candidate Comparison & Analytics
   • Skill Recommendations
   • Match History & Saved Candidates
   • REST API with 8+ Endpoints
```

---

## 🔍 Feature Guide

### Feature 1: Advanced AI Matching
**What it does**: Matches job descriptions with candidates using intelligent weighted scoring

**How to use**:
1. Go to http://localhost:5000
2. Enter a job description (e.g., "Python developer with AWS experience")
3. Click "Find Best Match"
4. See detailed breakdown of match scores

**Behind the scenes**:
- Exact matches (3.0 weight)
- Partial matches (1.5 weight)
- Category-based matching
- Education scoring
- Certification bonuses

---

### Feature 2: Save Your Favorite Candidates
**What it does**: Bookmark candidates for later review

**How to use**:
1. Find a matching candidate
2. Click "Save Candidate" button
3. Add optional notes
4. Access saved candidates anytime

**API Endpoint**:
```bash
POST /api/candidates/save
{
  "name": "Abhishek Kumar",
  "skills": ["Python", "AWS"],
  "match_score": 85.5,
  "notes": "Great for senior role"
}
```

---

### Feature 3: View Your Saved Candidates
**What it does**: See all your bookmarked candidates in one place

**How to use**:
1. In the UI, click "Saved Candidates"
2. View all your bookmarks with match scores

**API Endpoint**:
```bash
GET /api/candidates/saved
```

---

### Feature 4: Candidate Comparison
**What it does**: Compare multiple candidates side-by-side for the same job

**How to use**:
1. Find best matches for a job
2. Click "Compare Candidates"
3. See detailed comparison with pros/cons

**API Endpoint**:
```bash
POST /api/compare
{
  "job_description": "Senior Python developer...",
  "candidate_names": ["Alice Johnson", "Bob Smith"]
}
```

---

### Feature 5: Skill Recommendations
**What it does**: Shows what skills a candidate should learn for a job

**How to use**:
1. After viewing candidate
2. Click "Skill Recommendations"
3. See missing skills ranked by importance

**Example Missing Skills**:
- Kubernetes (High importance, DevOps category)
- Docker (Medium importance, DevOps category)
- TensorFlow (Low importance, Data category)

**API Endpoint**:
```bash
POST /api/recommendations/Abhishek%20Kumar
{
  "job_description": "Senior Python developer..."
}
```

---

### Feature 6: Match History
**What it does**: Keeps track of all your matching operations

**How to use**:
1. Click "History"
2. See past matches with timestamps
3. Analyze patterns

**API Endpoint**:
```bash
GET /api/history/matches?limit=10
```

**Returns**:
- Job description searched
- Best candidate matched
- Match score
- Matched skills
- Timestamp

---

### Feature 7: Analytics Dashboard
**What it does**: Shows overall platform insights

**Metrics Tracked**:
- Total matches performed
- Average match score
- Most frequently searched skills
- Total candidates analyzed

**How to use**:
1. Click "Analytics"
2. View performance metrics
3. Identify trends

**API Endpoint**:
```bash
GET /api/analytics
```

---

### Feature 8: Get All Candidates
**What it does**: View complete list of available candidates

**How to use**:
1. Click "All Candidates"
2. See complete candidate profiles
3. Quick scan of skills, education, experience

**API Endpoint**:
```bash
GET /api/candidates/all
```

---

## 💾 Database

### What is Stored?
- ✅ All matches you perform
- ✅ Candidates you save
- ✅ Your notes about candidates
- ✅ Matching history with timestamps
- ✅ Platform analytics

### Database File
- Location: `portfolio_selector.db` (auto-created)
- Type: SQLite (no external database needed)
- Backup: Copy the `.db` file to backup data

---

## 📊 Understanding Match Scores

### Score Breakdown
```
Score = (Exact Matches × 3.0 + Partial Matches × 1.5 + 
         Category Matches × 1.0 + Education Score + 
         Certification Bonus) / Total Possible × 100
```

### Score Meaning
- **90-100**: Perfect match - Ideal candidate
- **75-89**: Excellent fit - Highly recommended
- **60-74**: Good match - Consider for interview
- **40-59**: Fair match - May need training
- **Below 40**: Poor match - Not recommended

---

## 🔗 API Testing

### Using cURL

**Test 1: Advanced Match**
```bash
curl -X POST http://localhost:5000/match \
  -H "Content-Type: application/json" \
  -d '{"job_description": "Python developer with AWS", "use_advanced": true}'
```

**Test 2: Save Candidate**
```bash
curl -X POST http://localhost:5000/api/candidates/save \
  -H "Content-Type: application/json" \
  -d '{"name": "Abhishek Kumar", "skills": ["Python", "AWS"], "match_score": 85.5}'
```

**Test 3: Get Analytics**
```bash
curl http://localhost:5000/api/analytics
```

**Test 4: Get Match History**
```bash
curl http://localhost:5000/api/history/matches?limit=5
```

---

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| `ENHANCEMENT_SUMMARY.md` | Overview of all enhancements |
| `ENHANCED_API_DOCS.md` | Complete API reference |
| `QUICK_START.md` | Original setup guide |
| `README.md` | Project overview |

---

## ⚙️ Configuration

### Environment Variables (in `.env`)
```
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=dev-secret-key-change-in-production
S3_RESUME_URL=https://smart-portfolio-data.s3.us-east-1.amazonaws.com/sample_resumes.json
PORT=5000
HOST=0.0.0.0
```

### Change Port
```bash
# Run on port 8080 instead
PORT=8080 python app.py
```

---

## 🛠️ Troubleshooting

### Issue: Database Error
**Solution**: Delete `portfolio_selector.db` and restart app - it will recreate it

### Issue: Import Error
**Solution**: Install missing package
```bash
pip install -r requirements.txt
```

### Issue: Port Already in Use
**Solution**: Change port
```bash
PORT=5001 python app.py
```

### Issue: Candidates Not Loading
**Solution**: Check `sample_resumes.json` exists in project directory

---

## 🎓 Learning Path

### Beginner
1. Start with basic matching
2. Save your favorite candidates
3. View analytics

### Intermediate
4. Compare candidates
5. Get skill recommendations
6. Check match history

### Advanced
7. Use REST APIs directly
8. Build custom integrations
9. Analyze database with SQL

---

## 📈 Next Steps

1. **Explore the UI**: Try all new features
2. **Test the APIs**: Use the endpoint examples
3. **Save Candidates**: Build your candidate database
4. **Review History**: Analyze your matching patterns
5. **Check Analytics**: Monitor trends

---

## 🎉 You're All Set!

### What You Have Now:
- ✅ Advanced AI matching algorithm
- ✅ 8 powerful API endpoints
- ✅ SQLite database for persistence
- ✅ Detailed analytics
- ✅ Candidate comparison tools
- ✅ Skill recommendation engine
- ✅ Complete documentation

### What's Next:
- 🚀 Deploy to cloud (AWS/Azure)
- 📱 Build mobile app
- 🤖 Add ML models
- 🔐 Add authentication
- 📊 Create advanced reports

---

## 📞 Support

For issues or questions:
1. Check `ENHANCED_API_DOCS.md`
2. Review `ENHANCEMENT_SUMMARY.md`
3. Look at Flask debug output in terminal
4. Check database connectivity

---

**Enjoy your enhanced Smart Portfolio Selector! 🎯**

Version: 2.0
Last Updated: April 16, 2026
