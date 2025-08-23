
import threading
import time
import logging
import sys
import os

# Добавляем путь к проекту
sys.path.append(os.path.dirname(__file__))

def test_iiko_api():
    """Тестирование iiko API с миллиметровой точностью"""
    print("🚀 Запуск теста iiko API с новыми данными...\n")

    try:
        from project.iiko_integration import IikoAPI
        from project.config import IIKO_API_LOGIN, IIKO_ORG_ID, IIKO_TERMINAL_GROUP_ID

        # Инициализация с данными из config
        print(f"🔑 Используем API Login: {IIKO_API_LOGIN}")
        print(f"🏢 Organization ID: {IIKO_ORG_ID}")
        print(f"🖥️ Terminal Group ID: {IIKO_TERMINAL_GROUP_ID}")

        iiko = IikoAPI()  # Используем настройки из config по умолчанию
        iiko.token = None  # Принудительно сбрасываем токен

        # Шаг 1: Аутентификация
        print("\n🔐 Шаг 1: Аутентификация...")
        if iiko.authenticate(force_new=True):
            print("✅ Новый токен получен успешно!")
            print(f"🔐 Токен: {iiko.token[:30]}...")
        else:
            print("❌ Ошибка аутентификации")
            return

        # Шаг 2: Проверка организаций
        print("\n🏢 Шаг 2: Проверка организаций...")
        orgs_result = iiko.get_organizations()
        if orgs_result.get("success"):
            orgs = orgs_result.get("organizations", [])
            print(f"✅ Организаций найдено: {len(orgs)}")
            if orgs:
                org = orgs[0]
                print(f"   - Название: {org.get('name', 'Без названия')}")
                print(f"   - ID: {org.get('id')}")
                iiko.organization_id = org.get('id')
        else:
            print(f"❌ Ошибка получения организаций: {orgs_result.get('error')}")

        # Шаг 3: Проверка терминальных групп
        print("\n🖥️ Шаг 3: Проверка терминальных групп...")
        groups = iiko.get_terminal_groups()
        if groups:
            print(f"✅ Терминальных групп найдено: {len(groups)}")
            for group in groups:
                print(f"   - {group.get('name', 'Без названия')}: {group.get('id')}")
            # Устанавливаем первую группу
            if groups:
                iiko.terminal_group_id = groups[0]['id']
                print(f"🖥️ Установлен Terminal Group ID: {iiko.terminal_group_id}")
        else:
            print("❌ Терминальные группы не найдены")

        # Шаг 4: Проверка номенклатуры
        print("\n📦 Шаг 4: Проверка номенклатуры...")
        nomenclature = iiko.get_nomenclature()
        if nomenclature.get("success"):
            products = nomenclature.get("products", [])
            print(f"✅ Товаров в меню: {len(products)}")
            for i, product in enumerate(products[:3]):
                print(f"   {i+1}. {product.get('name', 'Без названия')}: {product.get('id')}")
        else:
            print(f"❌ Ошибка получения номенклатуры: {nomenclature.get('error')}")

        # Шаг 5: Проверка отчёта по продажам
        print("\n📊 Шаг 5: Проверка отчёта по продажам...")
        report = iiko.get_sales_report("2025-07-25T00:00:00", "2025-07-26T00:00:00")
        if report.get("success"):
            print("✅ Отчёт получен успешно!")
            data = report.get("data", {})
            print(f"📈 Структура отчёта: {type(data)}")
            if isinstance(data, dict):
                print(f"📋 Ключи отчёта: {list(data.keys())}")
            elif isinstance(data, list):
                print(f"📋 Записей в отчёте: {len(data)}")
        else:
            error_msg = report.get("error", "Неизвестная ошибка")
            if "401" in str(error_msg) and "not allowed" in str(error_msg):
                print("⚠️ 401 ошибка: API ключ не имеет прав на отчёты")
                print("💡 Это нормально для ограниченного ключа")
            else:
                print(f"❌ Ошибка при получении отчёта: {error_msg}")

        # Шаг 6: Проверка создания заказов
        print("\n🛒 Шаг 6: Проверка создания заказов...")
        order_result = iiko.create_order(
            external_number="REPLIT-PRECISION-001",
            phone="+79998887766"
        )

        if order_result.get("success"):
            if order_result.get("simulated"):
                print("⚠️ Заказ создан в демо-режиме (ограниченные права)")
                print(f"🆔 Demo Order ID: {order_result.get('order_id')}")
            else:
                print("✅ Реальный заказ создан в iiko!")
                print(f"🆔 Order ID: {order_result.get('order_id')}")
        else:
            print(f"❌ Ошибка создания заказа: {order_result.get('error')}")

        # Финальная проверка прав
        print("\n🔍 Финальная проверка прав доступа...")
        permissions = iiko.check_detailed_permissions()
        print(f"📊 Статус: {permissions.get('message')}")
        print(f"📈 Уровень доступа: {permissions.get('permission_level')}")

        # Итоговый результат
        print("\n" + "="*50)
        print("🎯 ИТОГОВЫЙ РЕЗУЛЬТАТ:")
        print(f"✅ Терминальная группа: {'найдена' if iiko.terminal_group_id else 'НЕ найдена'}")
        print(f"✅ Товары: {'загружены' if nomenclature.get('success') else 'НЕ загружены'}")
        print(f"✅ 401 исчез: {'ДА' if not ('401' in str(report.get('error', '')) and 'not allowed' in str(report.get('error', ''))) else 'НЕТ (ограниченные права)'}")
        print(f"✅ Аналитика: {'работает' if report.get('success') else 'ограничена правами'}")
        print("="*50)

    except Exception as e:
        print(f"❌ Критическая ошибка тестирования: {e}")
        import traceback
        traceback.print_exc()

def run_bot():
    """Запуск Telegram бота"""
    try:
        import asyncio
        from project.bot.bot import main as bot_main
        print("🤖 Запуск Telegram бота...")

        # Создаем новый event loop для потока
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        bot_main()
    except Exception as e:
        print(f"❌ Ошибка запуска бота: {e}")
        import traceback
        traceback.print_exc()

def run_web():
    """Запуск веб-приложения"""
    print("📁 Папка для загрузок: /home/runner/workspace/project/web/static/uploads")
    upload_folder = "/home/runner/workspace/project/web/static/uploads"
    print(f"📁 Папка существует: {os.path.exists(upload_folder)}")
    print(f"📁 Права на запись: {os.access(upload_folder, os.W_OK)}")

    # Автоматическая оптимизация БД при запуске
    try:
        print("🔧 Автоматическая оптимизация базы данных...")
        from project.database import Database
        db = Database()
        expired_count = db.cleanup_expired_qr_codes()
        if expired_count:
            print(f"🧹 Удалено истекших QR-кодов")
        print("✅ Оптимизация завершена")
    except Exception as e:
        print(f"⚠️ Ошибка оптимизации БД: {e}")

    # Загрузка веб-администраторов будет происходить автоматически при запуске Flask приложения

    print("🌐 Запуск веб-приложения на порту 5000...")
    try:
        from project.web.app import app
        app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
    except Exception as e:
        print(f"❌ Ошибка запуска веб-приложения: {e}")
        import traceback
        traceback.print_exc()

def monitor_processes():
    """Мониторинг и перезапуск упавших процессов"""
    print("🔄 Запуск монитора процессов...")
    
    bot_thread = None
    web_thread = None
    restart_count = 0
    max_restarts = 5
    
    while True:
        try:
            # Проверка бота
            if bot_thread is None or not bot_thread.is_alive():
                if restart_count < max_restarts:
                    print(f"🔄 Перезапуск бота... (попытка {restart_count + 1}/{max_restarts})")
                    bot_thread = threading.Thread(target=run_bot, daemon=True)
                    bot_thread.start()
                    restart_count += 1
                else:
                    print("❌ Превышено максимальное количество перезапусков бота")
            
            # Проверка веб-приложения
            if web_thread is None or not web_thread.is_alive():
                if restart_count < max_restarts:
                    print(f"🔄 Перезапуск веб-приложения... (попытка {restart_count + 1}/{max_restarts})")
                    web_thread = threading.Thread(target=run_web, daemon=True)
                    web_thread.start()
                else:
                    print("❌ Превышено максимальное количество перезапусков веб-приложения")
            
            # Если оба процесса работают, сбрасываем счетчик
            if (bot_thread and bot_thread.is_alive() and 
                web_thread and web_thread.is_alive()):
                restart_count = 0
            
            time.sleep(30)  # Проверка каждые 30 секунд
            
        except KeyboardInterrupt:
            print("\n🛑 Получен сигнал остановки")
            break
        except Exception as e:
            print(f"⚠️ Ошибка монитора: {e}")
            time.sleep(10)

if __name__ == "__main__":
    # Настройка логирования
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("🚀 Запуск Coffee Bot Project...")
    print("🚀 Автоматический полный запуск (бот + веб + монитор)...")
    monitor_processes()
