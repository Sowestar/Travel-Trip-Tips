"""
Blog Analytics Dashboard Routes
"""
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import HTMLResponse
from typing import Optional
from datetime import datetime, timezone, timedelta
import os
from pymongo import MongoClient
from dotenv import load_dotenv

router = APIRouter()

# MongoDB connection - lazy initialized
_client = None
_db = None

def _get_db():
    global _client, _db
    if _db is None:
        MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
        DB_NAME = os.environ.get('DB_NAME', 'travel_app')
        _client = MongoClient(MONGO_URL, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000)
        _db = _client[DB_NAME]
    return _db

class _LazyCollection:
    def __init__(self, getter):
        self._getter = getter
    def __getattr__(self, name):
        return getattr(self._getter(), name)

blog_posts = _LazyCollection(lambda: _get_db()['blog_posts'])
analytics_collection = _LazyCollection(lambda: _get_db()['analytics'])

# Analytics Token
ANALYTICS_TOKEN = os.getenv('WEEKLY_GENERATION_TOKEN')  # Reuse same token


# -----------------------------
# Analytics Overview
# -----------------------------
@router.get('/overview')
async def analytics_overview(token: str = Query(...)):
    """Get blog analytics overview"""
    try:
        if token != ANALYTICS_TOKEN:
            raise HTTPException(status_code=403, detail="Invalid analytics token")
        
        # Total articles
        total_articles = blog_posts.count_documents({'status': 'published'})
        
        # Articles by language
        articles_by_lang = {}
        for lang in ['fr', 'en', 'es', 'de']:
            count = blog_posts.count_documents({'status': 'published', 'language': lang})
            articles_by_lang[lang] = count
        
        # Articles by category
        pipeline_category = [
            {'$match': {'status': 'published'}},
            {'$group': {'_id': '$category', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}}
        ]
        category_results = list(blog_posts.aggregate(pipeline_category))
        articles_by_category = {r['_id']: r['count'] for r in category_results}
        
        # Auto-generated count
        auto_count = blog_posts.count_documents({'status': 'published', 'is_auto_generated': True})
        
        # Latest generation
        latest_auto = blog_posts.find_one(
            {'status': 'published', 'is_auto_generated': True},
            sort=[('created_at', -1)]
        )
        latest_generation = latest_auto.get('created_at') if latest_auto else None
        
        # Total authors
        authors = blog_posts.distinct('author_name', {'status': 'published'})
        total_authors = len(authors)
        
        return {
            'success': True,
            'total_articles': total_articles,
            'articles_by_language': articles_by_lang,
            'articles_by_category': articles_by_category,
            'auto_generated_count': auto_count,
            'manual_count': total_articles - auto_count,
            'total_authors': total_authors,
            'latest_generation': latest_generation.isoformat() if latest_generation else None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error in analytics overview: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# -----------------------------
# Top Articles
# -----------------------------
@router.get('/top-articles')
async def top_articles(
    token: str = Query(...),
    days: int = Query(30, ge=1, le=365),
    limit: int = Query(10, ge=1, le=50)
):
    """Get top performing articles"""
    try:
        if token != ANALYTICS_TOKEN:
            raise HTTPException(status_code=403, detail="Invalid analytics token")
        
        # Get articles with most views (from auto-generated data)
        articles = list(blog_posts.find(
            {'status': 'published'},
            {'id': 1, 'title': 1, 'language': 1, 'category': 1, 'views_count': 1, 'created_at': 1, '_id': 0}
        ).sort('views_count', -1).limit(limit))
        
        return {
            'success': True,
            'top_articles': articles,
            'period_days': days,
            'count': len(articles)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error in top articles: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# -----------------------------
# Authors Stats
# -----------------------------
@router.get('/authors-stats')
async def authors_stats(token: str = Query(...)):
    """Get statistics by author"""
    try:
        if token != ANALYTICS_TOKEN:
            raise HTTPException(status_code=403, detail="Invalid analytics token")
        
        pipeline = [
            {'$match': {'status': 'published'}},
            {'$group': {
                '_id': '$author_name',
                'articles_count': {'$sum': 1},
                'total_views': {'$sum': {'$ifNull': ['$views_count', 0]}},
                'languages': {'$addToSet': '$language'},
                'categories': {'$addToSet': '$category'}
            }},
            {'$sort': {'articles_count': -1}}
        ]
        
        results = list(blog_posts.aggregate(pipeline))
        
        authors = []
        for r in results:
            avg_views = r['total_views'] / r['articles_count'] if r['articles_count'] > 0 else 0
            authors.append({
                'name': r['_id'],
                'articles_count': r['articles_count'],
                'total_views': r['total_views'],
                'avg_views_per_article': round(avg_views, 1),
                'languages_count': len(r['languages']),
                'categories_count': len(r['categories'])
            })
        
        return {
            'success': True,
            'authors': authors,
            'total_authors': len(authors)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error in authors stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# -----------------------------
# Dashboard HTML
# -----------------------------
@router.get('/dashboard', response_class=HTMLResponse)
async def analytics_dashboard(token: str = Query(...)):
    """Analytics dashboard with charts"""
    try:
        if token != ANALYTICS_TOKEN:
            raise HTTPException(status_code=403, detail="Invalid analytics token")
        
        html = f"""
<!DOCTYPE html>
<html lang='fr'>
<head>
    <meta charset='UTF-8'>
    <meta name='viewport' content='width=device-width, initial-scale=1.0'>
    <title>📊 Dashboard Analytics - Blog TTT</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{ 
            max-width: 1400px; 
            margin: 0 auto; 
            background: white; 
            border-radius: 16px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .header h1 {{ font-size: 32px; margin-bottom: 10px; }}
        .header p {{ opacity: 0.9; font-size: 16px; }}
        
        .kpis {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 30px;
            background: #f8f9fa;
        }}
        .kpi-card {{
            background: white;
            padding: 20px;
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            text-align: center;
        }}
        .kpi-card .value {{
            font-size: 36px;
            font-weight: bold;
            color: #667eea;
            margin: 10px 0;
        }}
        .kpi-card .label {{
            color: #666;
            font-size: 14px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        .kpi-card .icon {{
            font-size: 32px;
            margin-bottom: 10px;
        }}
        
        .charts-section {{
            padding: 30px;
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 30px;
        }}
        .chart-container {{
            background: white;
            padding: 20px;
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        .chart-container h3 {{
            margin-bottom: 20px;
            color: #333;
            font-size: 18px;
        }}
        
        .table-section {{
            padding: 30px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            background: white;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        th {{
            background: #667eea;
            color: white;
            padding: 15px;
            text-align: left;
            font-weight: 600;
        }}
        td {{
            padding: 12px 15px;
            border-bottom: 1px solid #eee;
        }}
        tr:hover {{ background: #f8f9fa; }}
        
        .loading {{
            text-align: center;
            padding: 40px;
            color: #666;
        }}
        
        .refresh-btn {{
            position: fixed;
            bottom: 30px;
            right: 30px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 15px 30px;
            border-radius: 50px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
            transition: transform 0.2s;
        }}
        .refresh-btn:hover {{
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
        }}
    </style>
</head>
<body>
    <div class='container'>
        <div class='header'>
            <h1>📊 Dashboard Analytics - Blog TTT</h1>
            <p>Statistiques en temps réel de votre blog communautaire</p>
        </div>
        
        <div class='kpis' id='kpis'>
            <div class='loading'>Chargement des données...</div>
        </div>
        
        <div class='charts-section'>
            <div class='chart-container'>
                <h3>📈 Articles par Langue</h3>
                <canvas id='langChart'></canvas>
            </div>
            <div class='chart-container'>
                <h3>📊 Articles par Catégorie</h3>
                <canvas id='categoryChart'></canvas>
            </div>
        </div>
        
        <div class='table-section'>
            <h3 style='margin-bottom: 20px; color: #333;'>🏆 Top 10 Articles</h3>
            <table id='topArticlesTable'>
                <thead>
                    <tr>
                        <th>#</th>
                        <th>Titre</th>
                        <th>Langue</th>
                        <th>Catégorie</th>
                        <th>Vues</th>
                    </tr>
                </thead>
                <tbody>
                    <tr><td colspan='5' class='loading'>Chargement...</td></tr>
                </tbody>
            </table>
        </div>
        
        <div class='table-section'>
            <h3 style='margin-bottom: 20px; color: #333;'>✍️ Statistiques par Auteur</h3>
            <table id='authorsTable'>
                <thead>
                    <tr>
                        <th>Auteur</th>
                        <th>Articles</th>
                        <th>Vues Totales</th>
                        <th>Moy. Vues/Article</th>
                        <th>Langues</th>
                    </tr>
                </thead>
                <tbody>
                    <tr><td colspan='5' class='loading'>Chargement...</td></tr>
                </tbody>
            </table>
        </div>
    </div>
    
    <button class='refresh-btn' onclick='loadData()'>🔄 Rafraîchir</button>
    
    <script>
        const TOKEN = '{token}';
        const BASE_URL = window.location.origin;
        
        let langChart, categoryChart;
        
        async function loadData() {{
            try {{
                // Load overview
                const overviewRes = await fetch(`${{BASE_URL}}/api/blog-analytics/overview?token=${{TOKEN}}`);
                const overview = await overviewRes.json();
                
                // Update KPIs
                document.getElementById('kpis').innerHTML = `
                    <div class='kpi-card'>
                        <div class='icon'>📝</div>
                        <div class='value'>${{overview.total_articles}}</div>
                        <div class='label'>Articles Publiés</div>
                    </div>
                    <div class='kpi-card'>
                        <div class='icon'>✍️</div>
                        <div class='value'>${{overview.total_authors}}</div>
                        <div class='label'>Auteurs</div>
                    </div>
                    <div class='kpi-card'>
                        <div class='icon'>🤖</div>
                        <div class='value'>${{overview.auto_generated_count}}</div>
                        <div class='label'>Articles Auto</div>
                    </div>
                    <div class='kpi-card'>
                        <div class='icon'>✏️</div>
                        <div class='value'>${{overview.manual_count}}</div>
                        <div class='label'>Articles Manuels</div>
                    </div>
                `;
                
                // Language chart
                const langCtx = document.getElementById('langChart').getContext('2d');
                if (langChart) langChart.destroy();
                langChart = new Chart(langCtx, {{
                    type: 'bar',
                    data: {{
                        labels: ['Français', 'English', 'Español', 'Deutsch'],
                        datasets: [{{
                            label: 'Articles',
                            data: [
                                overview.articles_by_language.fr,
                                overview.articles_by_language.en,
                                overview.articles_by_language.es,
                                overview.articles_by_language.de
                            ],
                            backgroundColor: ['#667eea', '#764ba2', '#f093fb', '#4facfe']
                        }}]
                    }},
                    options: {{
                        responsive: true,
                        plugins: {{ legend: {{ display: false }} }}
                    }}
                }});
                
                // Category chart
                const categoryCtx = document.getElementById('categoryChart').getContext('2d');
                const categories = Object.keys(overview.articles_by_category);
                const categoryCounts = Object.values(overview.articles_by_category);
                
                if (categoryChart) categoryChart.destroy();
                categoryChart = new Chart(categoryCtx, {{
                    type: 'doughnut',
                    data: {{
                        labels: categories,
                        datasets: [{{
                            data: categoryCounts,
                            backgroundColor: ['#667eea', '#764ba2', '#f093fb', '#4facfe', '#43e97b']
                        }}]
                    }},
                    options: {{
                        responsive: true
                    }}
                }});
                
                // Top articles
                const topRes = await fetch(`${{BASE_URL}}/api/blog-analytics/top-articles?token=${{TOKEN}}&limit=10`);
                const topData = await topRes.json();
                
                const topTableBody = document.querySelector('#topArticlesTable tbody');
                topTableBody.innerHTML = topData.top_articles.map((article, i) => `
                    <tr>
                        <td>${{i + 1}}</td>
                        <td>${{article.title.substring(0, 60)}}...</td>
                        <td>${{article.language.toUpperCase()}}</td>
                        <td>${{article.category}}</td>
                        <td><strong>${{article.views_count || 0}}</strong></td>
                    </tr>
                `).join('');
                
                // Authors stats
                const authorsRes = await fetch(`${{BASE_URL}}/api/blog-analytics/authors-stats?token=${{TOKEN}}`);
                const authorsData = await authorsRes.json();
                
                const authorsTableBody = document.querySelector('#authorsTable tbody');
                authorsTableBody.innerHTML = authorsData.authors.map(author => `
                    <tr>
                        <td>${{author.name}}</td>
                        <td>${{author.articles_count}}</td>
                        <td>${{author.total_views}}</td>
                        <td>${{author.avg_views_per_article}}</td>
                        <td>${{author.languages_count}}</td>
                    </tr>
                `).join('');
                
            }} catch (error) {{
                console.error('Error loading data:', error);
                alert('Erreur lors du chargement des données');
            }}
        }}
        
        // Load on page load
        loadData();
    </script>
</body>
</html>
        """
        
        return HTMLResponse(content=html)
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error in dashboard: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
