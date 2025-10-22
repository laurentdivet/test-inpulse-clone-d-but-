#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔍 AUDIT COMPLET DU PROJET DÉLICE'GO
====================================
Vérification exhaustive de l'architecture, configuration, 
sécurité, performance et bonnes pratiques.
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from typing import Dict, List, Any

# Configuration des chemins
PROJECT_ROOT = Path("/Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone")
BACKEND_DIR = PROJECT_ROOT / "backend"
FRONTEND_DIR = PROJECT_ROOT / "frontend"

class ProjectAuditor:
    def __init__(self):
        self.report = {
            "timestamp": None,
            "project_info": {},
            "architecture": {},
            "backend": {},
            "frontend": {},
            "database": {},
            "security": {},
            "performance": {},
            "deployment": {},
            "recommendations": [],
            "score": {"total": 0, "max": 100}
        }
        
    def run_audit(self):
        """Exécute l'audit complet"""
        print("🔍 DÉMARRAGE DE L'AUDIT COMPLET")
        print("=" * 50)
        
        self.analyze_project_structure()
        self.analyze_backend()
        self.analyze_frontend()
        self.analyze_database()
        self.analyze_security()
        self.analyze_performance()
        self.analyze_deployment()
        self.calculate_score()
        self.generate_recommendations()
        
        return self.report
    
    def analyze_project_structure(self):
        """Analyse la structure générale du projet"""
        print("\n📁 ANALYSE DE LA STRUCTURE DU PROJET")
        print("-" * 40)
        
        # Fichiers racine importants
        root_files = {
            "README.md": PROJECT_ROOT / "README.md",
            ".env": PROJECT_ROOT / ".env", 
            "docker-compose.yml": PROJECT_ROOT / "docker-compose.yml",
            "package.json": PROJECT_ROOT / "package.json",
            "requirements.txt": PROJECT_ROOT / "requirements.txt",
            ".gitignore": PROJECT_ROOT / ".gitignore"
        }
        
        structure = {}
        for name, path in root_files.items():
            exists = path.exists()
            structure[name] = {
                "exists": exists,
                "path": str(path),
                "size": path.stat().st_size if exists else 0
            }
            print(f"  {'✅' if exists else '❌'} {name}")
        
        # Analyse des dossiers principaux
        main_dirs = ["backend", "frontend", "api", "client", "docs", "scripts"]
        directories = {}
        
        for dir_name in main_dirs:
            dir_path = PROJECT_ROOT / dir_name
            if dir_path.exists():
                file_count = len(list(dir_path.rglob("*")))
                directories[dir_name] = {
                    "exists": True,
                    "file_count": file_count,
                    "path": str(dir_path)
                }
                print(f"  ✅ {dir_name}/ ({file_count} fichiers)")
            else:
                directories[dir_name] = {"exists": False}
                print(f"  ❌ {dir_name}/")
        
        self.report["architecture"] = {
            "root_files": structure,
            "directories": directories,
            "project_type": "Full-Stack Restaurant Management System"
        }
    
    def analyze_backend(self):
        """Analyse du backend Python"""
        print("\n🐍 ANALYSE DU BACKEND PYTHON")
        print("-" * 40)
        
        backend_analysis = {
            "framework": "FastAPI + SQLAlchemy",
            "python_files": [],
            "models": [],
            "api_endpoints": [],
            "database_config": {},
            "migrations": {},
            "tests": {},
            "dependencies": {}
        }
        
        if BACKEND_DIR.exists():
            # Fichiers Python principaux
            python_files = list(BACKEND_DIR.rglob("*.py"))
            backend_analysis["python_files"] = [str(f.relative_to(BACKEND_DIR)) for f in python_files]
            print(f"  📄 {len(python_files)} fichiers Python trouvés")
            
            # Modèles
            models_dir = BACKEND_DIR / "models"
            if models_dir.exists():
                model_files = list(models_dir.glob("*.py"))
                backend_analysis["models"] = [f.stem for f in model_files if f.stem != "__init__"]
                print(f"  📊 {len(backend_analysis['models'])} modèles: {', '.join(backend_analysis['models'][:5])}...")
            
            # Migrations Alembic
            alembic_dir = BACKEND_DIR / "alembic"
            if alembic_dir.exists():
                versions_dir = alembic_dir / "versions"
                if versions_dir.exists():
                    migrations = list(versions_dir.glob("*.py"))
                    backend_analysis["migrations"] = {
                        "count": len(migrations),
                        "latest": migrations[-1].name if migrations else None
                    }
                    print(f"  🔄 {len(migrations)} migrations Alembic")
            
            # Configuration base de données
            db_file = BACKEND_DIR / "db.py"
            if db_file.exists():
                content = db_file.read_text()
                backend_analysis["database_config"] = {
                    "file_exists": True,
                    "uses_mysql": "mysql" in content.lower(),
                    "uses_sqlalchemy": "sqlalchemy" in content.lower(),
                    "has_connection_pool": "pool" in content.lower()
                }
                print("  ✅ Configuration DB trouvée")
            
            # Tests
            test_files = list(BACKEND_DIR.rglob("test_*.py")) + list(BACKEND_DIR.rglob("*_test.py"))
            backend_analysis["tests"] = {
                "count": len(test_files),
                "files": [str(f.relative_to(BACKEND_DIR)) for f in test_files]
            }
            print(f"  🧪 {len(test_files)} fichiers de test")
            
        self.report["backend"] = backend_analysis
    
    def analyze_frontend(self):
        """Analyse du frontend"""
        print("\n⚛️ ANALYSE DU FRONTEND")
        print("-" * 40)
        
        frontend_analysis = {
            "framework": "Détection automatique",
            "package_json": {},
            "components": [],
            "assets": {},
            "build_config": {}
        }
        
        # Vérifier différents dossiers frontend possibles
        frontend_dirs = [FRONTEND_DIR, PROJECT_ROOT / "client", PROJECT_ROOT / "ui"]
        
        for frontend_dir in frontend_dirs:
            if frontend_dir.exists():
                print(f"  📂 Frontend trouvé dans: {frontend_dir.name}")
                
                # package.json
                package_json = frontend_dir / "package.json"
                if package_json.exists():
                    try:
                        with open(package_json) as f:
                            pkg_data = json.load(f)
                        frontend_analysis["package_json"] = {
                            "name": pkg_data.get("name"),
                            "version": pkg_data.get("version"),
                            "dependencies_count": len(pkg_data.get("dependencies", {})),
                            "dev_dependencies_count": len(pkg_data.get("devDependencies", {}))
                        }
                        
                        # Détecter le framework
                        deps = pkg_data.get("dependencies", {})
                        if "react" in deps:
                            frontend_analysis["framework"] = "React"
                        elif "vue" in deps:
                            frontend_analysis["framework"] = "Vue.js"
                        elif "angular" in deps:
                            frontend_analysis["framework"] = "Angular"
                        elif "@next" in str(deps):
                            frontend_analysis["framework"] = "Next.js"
                        
                        print(f"  ⚛️ Framework: {frontend_analysis['framework']}")
                        print(f"  📦 {frontend_analysis['package_json']['dependencies_count']} dépendances")
                        
                    except Exception as e:
                        print(f"  ❌ Erreur lecture package.json: {e}")
                
                # Composants/fichiers JS/TS
                js_files = list(frontend_dir.rglob("*.js")) + list(frontend_dir.rglob("*.jsx")) + list(frontend_dir.rglob("*.ts")) + list(frontend_dir.rglob("*.tsx"))
                frontend_analysis["components"] = [str(f.relative_to(frontend_dir)) for f in js_files]
                print(f"  📄 {len(js_files)} fichiers JS/TS")
                
                break
        else:
            print("  ❌ Aucun dossier frontend détecté")
        
        self.report["frontend"] = frontend_analysis
    
    def analyze_database(self):
        """Analyse de la configuration et état de la base de données"""
        print("\n🗄️ ANALYSE DE LA BASE DE DONNÉES")
        print("-" * 40)
        
        db_analysis = {
            "type": "MySQL",
            "connection_status": "Non testé",
            "schema_status": "Non vérifié",
            "tables_count": 0,
            "migrations_status": "Non vérifié"
        }
        
        # Tester la connexion à la base
        try:
            if BACKEND_DIR.exists():
                sys.path.insert(0, str(BACKEND_DIR))
                from pathlib import Path
                from dotenv import load_dotenv
                load_dotenv(PROJECT_ROOT / ".env")
                
                from backend.db import engine
                
                with engine.connect() as conn:
                    # Test de connexion
                    result = conn.execute("SELECT 1").fetchone()
                    if result:
                        db_analysis["connection_status"] = "✅ Connecté"
                        print("  ✅ Connexion base de données réussie")
                        
                        # Compter les tables
                        tables_result = conn.execute("SHOW TABLES").fetchall()
                        db_analysis["tables_count"] = len(tables_result)
                        print(f"  📊 {len(tables_result)} tables trouvées")
                        
                        # Vérifier l'état du schéma (utiliser notre script de validation)
                        validation_script = BACKEND_DIR / "scripts" / "validate_schema.py"
                        if validation_script.exists():
                            try:
                                result = subprocess.run(
                                    ["python", str(validation_script)], 
                                    capture_output=True, 
                                    text=True, 
                                    cwd=str(BACKEND_DIR)
                                )
                                if "SCORE GLOBAL" in result.stdout:
                                    score_line = [l for l in result.stdout.split('\n') if 'SCORE GLOBAL' in l][0]
                                    db_analysis["schema_status"] = score_line
                                    print(f"  📈 Schéma: {score_line}")
                            except Exception as e:
                                print(f"  ⚠️ Erreur validation schéma: {e}")
                        
        except Exception as e:
            db_analysis["connection_status"] = f"❌ Erreur: {str(e)[:50]}..."
            print(f"  ❌ Erreur connexion DB: {e}")
        
        self.report["database"] = db_analysis
    
    def analyze_security(self):
        """Analyse de sécurité"""
        print("\n🔒 ANALYSE DE SÉCURITÉ")
        print("-" * 40)
        
        security_issues = []
        security_score = 100
        
        # Vérifier .env
        env_file = PROJECT_ROOT / ".env"
        if env_file.exists():
            content = env_file.read_text()
            
            # Mots de passe faibles
            if "password" in content.lower() or "123456" in content:
                security_issues.append("Mots de passe potentiellement faibles dans .env")
                security_score -= 20
            
            # Clés secrètes exposées
            if "SECRET" in content and len(content.split("SECRET")[1].split("=")[1].split()[0]) < 32:
                security_issues.append("Clés secrètes trop courtes")
                security_score -= 15
            
            print("  ✅ Fichier .env présent")
        else:
            security_issues.append("Fichier .env manquant")
            security_score -= 30
        
        # Vérifier .gitignore
        gitignore = PROJECT_ROOT / ".gitignore"
        if gitignore.exists():
            content = gitignore.read_text()
            if ".env" not in content:
                security_issues.append(".env non ignoré dans .gitignore")
                security_score -= 25
            print("  ✅ .gitignore présent")
        else:
            security_issues.append(".gitignore manquant")
            security_score -= 20
        
        # Vérifier les dépendances avec des vulnérabilités connues
        requirements_file = PROJECT_ROOT / "requirements.txt"
        if requirements_file.exists():
            try:
                result = subprocess.run(
                    ["pip", "list", "--outdated"], 
                    capture_output=True, 
                    text=True
                )
                outdated_count = len(result.stdout.split('\n')) - 3
                if outdated_count > 10:
                    security_issues.append(f"{outdated_count} dépendances Python obsolètes")
                    security_score -= 10
                print(f"  📦 {outdated_count} dépendances obsolètes détectées")
            except:
                pass
        
        self.report["security"] = {
            "score": security_score,
            "issues": security_issues,
            "recommendations": [
                "Utiliser des mots de passe forts (>16 caractères)",
                "Générer des clés secrètes robustes",
                "Garder les dépendances à jour",
                "Implémenter l'authentification JWT",
                "Utiliser HTTPS en production"
            ]
        }
        
        for issue in security_issues:
            print(f"  ⚠️ {issue}")
    
    def analyze_performance(self):
        """Analyse des performances"""
        print("\n⚡ ANALYSE DES PERFORMANCES")
        print("-" * 40)
        
        perf_analysis = {
            "database_indexes": "Non vérifié",
            "caching": "Non détecté",
            "async_support": "Non vérifié",
            "recommendations": []
        }
        
        # Vérifier les index de base de données
        try:
            if BACKEND_DIR.exists():
                sys.path.insert(0, str(BACKEND_DIR))
                from backend.db import engine
                
                with engine.connect() as conn:
                    # Vérifier les index
                    result = conn.execute("""
                        SELECT COUNT(*) as index_count 
                        FROM information_schema.statistics 
                        WHERE table_schema = DATABASE()
                        AND index_name != 'PRIMARY'
                    """).fetchone()
                    
                    index_count = result[0] if result else 0
                    perf_analysis["database_indexes"] = f"{index_count} index trouvés"
                    print(f"  📊 {index_count} index de performance")
                    
                    if index_count < 10:
                        perf_analysis["recommendations"].append("Ajouter plus d'index pour optimiser les requêtes")
        except:
            pass
        
        # Vérifier le support async
        if BACKEND_DIR.exists():
            python_files = list(BACKEND_DIR.rglob("*.py"))
            async_files = []
            for file in python_files:
                try:
                    content = file.read_text()
                    if "async def" in content or "await" in content:
                        async_files.append(file.name)
                except:
                    pass
            
            perf_analysis["async_support"] = f"{len(async_files)} fichiers avec async/await"
            print(f"  ⚡ {len(async_files)} fichiers utilisent async/await")
        
        # Vérifier le cache
        cache_indicators = ["redis", "memcached", "@cache", "lru_cache"]
        cache_found = False
        
        if BACKEND_DIR.exists():
            for file in BACKEND_DIR.rglob("*.py"):
                try:
                    content = file.read_text().lower()
                    if any(indicator in content for indicator in cache_indicators):
                        cache_found = True
                        break
                except:
                    pass
        
        perf_analysis["caching"] = "✅ Détecté" if cache_found else "❌ Non implémenté"
        print(f"  🚀 Cache: {perf_analysis['caching']}")
        
        if not cache_found:
            perf_analysis["recommendations"].append("Implémenter un système de cache (Redis)")
        
        self.report["performance"] = perf_analysis
    
    def analyze_deployment(self):
        """Analyse de la configuration de déploiement"""
        print("\n🚀 ANALYSE DU DÉPLOIEMENT")
        print("-" * 40)
        
        deployment_analysis = {
            "docker": False,
            "ci_cd": False,
            "environment_configs": [],
            "monitoring": False,
            "backup_strategy": False
        }
        
        # Docker
        docker_files = [
            "Dockerfile", 
            "docker-compose.yml", 
            "docker-compose.production.yml"
        ]
        
        for docker_file in docker_files:
            if (PROJECT_ROOT / docker_file).exists():
                deployment_analysis["docker"] = True
                deployment_analysis["environment_configs"].append(docker_file)
                print(f"  🐳 {docker_file} trouvé")
        
        # CI/CD
        ci_dirs = [".github", ".gitlab-ci.yml", "Jenkinsfile"]
        for ci_config in ci_dirs:
            if (PROJECT_ROOT / ci_config).exists():
                deployment_analysis["ci_cd"] = True
                print(f"  🔄 Configuration CI/CD: {ci_config}")
        
        # Scripts de déploiement
        deploy_scripts = list(PROJECT_ROOT.glob("*deploy*")) + list(PROJECT_ROOT.glob("*setup*"))
        if deploy_scripts:
            print(f"  📜 {len(deploy_scripts)} scripts de déploiement trouvés")
        
        # Monitoring
        monitoring_files = ["prometheus.yml", "grafana", "monitoring"]
        for mon_file in monitoring_files:
            if any(PROJECT_ROOT.rglob(f"*{mon_file}*")):
                deployment_analysis["monitoring"] = True
                print(f"  📊 Configuration monitoring: {mon_file}")
                break
        
        self.report["deployment"] = deployment_analysis
    
    def calculate_score(self):
        """Calcul du score global du projet"""
        score = 0
        max_score = 100
        
        # Structure (20 points)
        structure_score = 0
        if self.report["architecture"]["root_files"]["README.md"]["exists"]:
            structure_score += 3
        if self.report["architecture"]["root_files"][".env"]["exists"]:
            structure_score += 3
        if self.report["architecture"]["directories"]["backend"]["exists"]:
            structure_score += 7
        if self.report["architecture"]["directories"]["frontend"]["exists"]:
            structure_score += 4
        if self.report["architecture"]["root_files"]["docker-compose.yml"]["exists"]:
            structure_score += 3
        
        # Backend (25 points)
        backend_score = 0
        if self.report["backend"]["models"]:
            backend_score += 8
        if self.report["backend"]["migrations"]["count"] > 0:
            backend_score += 5
        if self.report["backend"]["database_config"].get("file_exists"):
            backend_score += 7
        if self.report["backend"]["tests"]["count"] > 0:
            backend_score += 5
        
        # Base de données (20 points)
        db_score = 0
        if "✅" in self.report["database"]["connection_status"]:
            db_score += 10
        if self.report["database"]["tables_count"] > 10:
            db_score += 5
        if "SCORE GLOBAL" in str(self.report["database"]["schema_status"]):
            db_score += 5
        
        # Sécurité (15 points)
        security_score = min(15, self.report["security"]["score"] * 15 // 100)
        
        # Performance (10 points)
        perf_score = 5  # Score de base
        if "✅" in self.report["performance"]["caching"]:
            perf_score += 3
        if "async" in self.report["performance"]["async_support"]:
            perf_score += 2
        
        # Déploiement (10 points)
        deploy_score = 0
        if self.report["deployment"]["docker"]:
            deploy_score += 5
        if self.report["deployment"]["ci_cd"]:
            deploy_score += 3
        if self.report["deployment"]["monitoring"]:
            deploy_score += 2
        
        total_score = structure_score + backend_score + db_score + security_score + perf_score + deploy_score
        
        self.report["score"] = {
            "total": total_score,
            "max": max_score,
            "percentage": round((total_score / max_score) * 100, 1),
            "breakdown": {
                "structure": f"{structure_score}/20",
                "backend": f"{backend_score}/25", 
                "database": f"{db_score}/20",
                "security": f"{security_score}/15",
                "performance": f"{perf_score}/10",
                "deployment": f"{deploy_score}/10"
            }
        }
    
    def generate_recommendations(self):
        """Génère des recommandations basées sur l'analyse"""
        recommendations = []
        
        # Recommandations basées sur le score
        if self.report["score"]["total"] < 50:
            recommendations.append("🚨 URGENT: Le projet nécessite une refactorisation majeure")
        elif self.report["score"]["total"] < 70:
            recommendations.append("⚠️ Le projet a besoin d'améliorations importantes")
        elif self.report["score"]["total"] < 85:
            recommendations.append("✅ Bon projet, quelques optimisations possibles")
        else:
            recommendations.append("🎉 Excellent projet, très bien structuré !")
        
        # Recommandations spécifiques
        if not self.report["architecture"]["root_files"]["README.md"]["exists"]:
            recommendations.append("📖 Ajouter un README.md détaillé")
        
        if not self.report["backend"]["tests"]["count"]:
            recommendations.append("🧪 Implémenter des tests unitaires")
        
        if "❌" in self.report["database"]["connection_status"]:
            recommendations.append("🗄️ Corriger la configuration de base de données")
        
        if not self.report["deployment"]["docker"]:
            recommendations.append("🐳 Containeriser l'application avec Docker")
        
        if self.report["security"]["score"] < 80:
            recommendations.append("🔒 Renforcer la sécurité (mots de passe, HTTPS)")
        
        self.report["recommendations"] = recommendations

def main():
    auditor = ProjectAuditor()
    report = auditor.run_audit()
    
    print("\n" + "="*60)
    print("📊 RAPPORT FINAL")
    print("="*60)
    
    print(f"\n🎯 SCORE GLOBAL: {report['score']['total']}/{report['score']['max']} ({report['score']['percentage']}%)")
    print(f"\n📋 DÉTAIL DES SCORES:")
    for category, score in report['score']['breakdown'].items():
        print(f"   {category.capitalize()}: {score}")
    
    print(f"\n💡 RECOMMANDATIONS:")
    for i, rec in enumerate(report['recommendations'], 1):
        print(f"   {i}. {rec}")
    
    print(f"\n📈 RÉSUMÉ EXÉCUTIF:")
    if report['score']['percentage'] >= 85:
        print("   🎉 EXCELLENT - Projet très bien structuré et optimisé")
    elif report['score']['percentage'] >= 70:
        print("   ✅ BON - Projet fonctionnel avec quelques améliorations possibles")
    elif report['score']['percentage'] >= 50:
        print("   ⚠️ MOYEN - Projet à améliorer sur plusieurs aspects")
    else:
        print("   🚨 CRITIQUE - Projet nécessitant une refactorisation majeure")
    
    # Sauvegarder le rapport
    report_file = PROJECT_ROOT / "project_audit_report.json"
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Rapport détaillé sauvegardé: {report_file}")

if __name__ == "__main__":
    main()