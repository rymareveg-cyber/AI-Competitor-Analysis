"""
Скрипт для автоматического сбора данных о конкурентах
Использует parser_service для создания скриншотов и сбора данных
"""
import asyncio
import json
import sys
import os
from pathlib import Path
from datetime import datetime
import logging

# Добавляем корневую директорию в путь
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.config import settings
from backend.services.parser_service import parser_service
from backend.services.openai_service import openai_service

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)


async def collect_competitor_data(competitor: dict, data_dir: Path):
    """
    Собрать данные одного конкурента
    """
    logger.info("=" * 60)
    logger.info(f"📊 СБОР ДАННЫХ: {competitor['name']}")
    logger.info(f"   URL: {competitor['url']}")
    logger.info("=" * 60)
    
    # Создаём папку конкурента
    competitor_dir = data_dir / competitor['name'].lower().replace(' ', '_')
    competitor_dir.mkdir(parents=True, exist_ok=True)
    
    # Папки для разных типов данных
    landing_pages_dir = competitor_dir / "landing_pages"
    landing_pages_dir.mkdir(exist_ok=True)
    
    reports_dir = competitor_dir / "reports"
    reports_dir.mkdir(exist_ok=True)
    
    metadata = {
        "competitor_name": competitor['name'],
        "url": competitor['url'],
        "description": competitor['description'],
        "collection_date": datetime.now().isoformat(),
        "screenshots": [],
        "reports": [],
        "analysis": None,
        "notes": ""
    }
    
    try:
        # Парсим сайт и создаём скриншот
        logger.info("🌐 Парсинг сайта и создание скриншота...")
        title, h1, first_paragraph, screenshot_bytes, error = await parser_service.parse_url(competitor['url'])
        
        if error:
            logger.error(f"❌ Ошибка парсинга: {error}")
            metadata['notes'] = f"Ошибка при сборе данных: {error}"
        else:
            # Сохраняем скриншот
            if screenshot_bytes:
                screenshot_path = competitor_dir / "screenshot.png"
                with open(screenshot_path, 'wb') as f:
                    f.write(screenshot_bytes)
                logger.info(f"✓ Скриншот сохранён: {screenshot_path}")
                metadata['screenshots'].append("screenshot.png")
            
            # Сохраняем метаданные страницы
            metadata['title'] = title
            metadata['h1'] = h1
            metadata['first_paragraph'] = first_paragraph[:500] if first_paragraph else None
            
            # Анализируем сайт через AI
            if screenshot_bytes:
                logger.info("🤖 AI-анализ сайта...")
                screenshot_base64 = parser_service.screenshot_to_base64(screenshot_bytes)
                analysis = await openai_service.analyze_website_screenshot(
                    screenshot_base64=screenshot_base64,
                    url=competitor['url'],
                    title=title,
                    h1=h1,
                    first_paragraph=first_paragraph
                )
                
                # Сохраняем анализ в метаданные
                metadata['analysis'] = {
                    "strengths": analysis.strengths,
                    "weaknesses": analysis.weaknesses,
                    "unique_offers": analysis.unique_offers,
                    "recommendations": analysis.recommendations,
                    "summary": analysis.summary,
                    "automation_score": analysis.automation_score,
                    "tech_stack": analysis.tech_stack,
                    "integration_capabilities": analysis.integration_capabilities,
                    "b2b_focus_score": analysis.b2b_focus_score,
                    "regional_presence": analysis.regional_presence
                }
                logger.info(f"✓ Анализ завершён:")
                logger.info(f"  - Automation score: {analysis.automation_score}/10")
                logger.info(f"  - B2B focus: {analysis.b2b_focus_score}/10")
                logger.info(f"  - Tech stack: {', '.join(analysis.tech_stack[:5])}")
        
        # Сохраняем метаданные
        metadata_path = competitor_dir / "metadata.json"
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        logger.info(f"✓ Метаданные сохранены: {metadata_path}")
        
        logger.info("✅ Сбор данных завершён успешно")
        return True
        
    except Exception as e:
        logger.error(f"❌ Ошибка при сборе данных: {e}")
        metadata['notes'] = f"Ошибка: {str(e)}"
        
        # Сохраняем метаданные даже при ошибке
        metadata_path = competitor_dir / "metadata.json"
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        
        return False


async def main():
    """
    Главная функция - собирает данные всех конкурентов
    """
    logger.info("=" * 60)
    logger.info("🚀 АВТОМАТИЧЕСКИЙ СБОР ДАННЫХ КОНКУРЕНТОВ")
    logger.info("=" * 60)
    logger.info(f"Конкурентов для анализа: {len(settings.competitors)}")
    logger.info("")
    
    # Путь к папке data
    project_root = Path(__file__).parent.parent
    data_dir = project_root / "data"
    data_dir.mkdir(exist_ok=True)
    
    # Статистика
    success_count = 0
    failed_count = 0
    
    # Собираем данные каждого конкурента
    for i, competitor in enumerate(settings.competitors, 1):
        logger.info(f"\n[{i}/{len(settings.competitors)}] Обработка: {competitor['name']}")
        
        success = await collect_competitor_data(competitor, data_dir)
        
        if success:
            success_count += 1
        else:
            failed_count += 1
        
        # Пауза между запросами
        if i < len(settings.competitors):
            logger.info("⏳ Пауза 3 секунды перед следующим конкурентом...")
            await asyncio.sleep(3)
    
    # Итоговая статистика
    logger.info("")
    logger.info("=" * 60)
    logger.info("📊 ИТОГОВАЯ СТАТИСТИКА")
    logger.info("=" * 60)
    logger.info(f"✅ Успешно собрано: {success_count}")
    logger.info(f"❌ Ошибок: {failed_count}")
    logger.info(f"📁 Данные сохранены в: {data_dir}")
    logger.info("")
    logger.info("💡 Для просмотра результатов:")
    logger.info(f"   - Откройте папку: {data_dir}")
    logger.info("   - Проверьте файлы metadata.json в каждой подпапке")
    logger.info("   - Скриншоты сохранены как screenshot.png")
    logger.info("=" * 60)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("\n⚠️ Прервано пользователем")
    except Exception as e:
        logger.error(f"\n❌ Критическая ошибка: {e}")
        raise

