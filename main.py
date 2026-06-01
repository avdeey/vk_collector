import sys
import config
from data_collector import DataCollector
from data_processor import DataProcessor

def main():


    if config.VK_SERVICE_TOKEN == 'ваш_сервисный_ключ_доступа':
        print("\n[ОШИБКА] Сервисный токен не настроен!")
        print("Пожалуйста, откройте файл config.py и вставьте ваш сервисный ключ VK API")
        sys.exit(1)


    domain = input("\nВведите короткое имя сообщества: ").strip()
    if not domain:
        print("Ошибка: имя сообщества не может быть пустым")
        sys.exit(1)

    try:
        posts_count = int(input(f"Количество постов (по умолчанию {config.DEFAULT_POSTS_COUNT}): ") or config.DEFAULT_POSTS_COUNT)
    except:
        posts_count = config.DEFAULT_POSTS_COUNT


    collector = DataCollector()
    results, engagement, group_name = collector.collect_activity_data(domain, posts_count)

    if not results:
        print("\n[ОШИБКА] Не удалось собрать данные.")
        sys.exit(1)


    processor = DataProcessor()
    df = processor.create_dataframe(results)
    

    print("\n" + "="*60)
    print("СВОДНАЯ СТАТИСТИКА АКТИВНОСТИ")
    print("="*60)
    print(f"Всего уникальных пользователей: {len(df)}")
    print(f"Всего лайков: {df['likes'].sum()}")
    print(f"Всего комментариев: {df['comments'].sum()}")
    print(f"Средний балл активности: {df['activity_score'].mean():.2f}")
    print(f"Максимальный балл активности: {df['activity_score'].max()}")
    
    print("\n ВОВЛЕЧЕННОСТЬ АУДИТОРИИ:")
    print(f"   Коэффициент вовлеченности (ER): {engagement['er_by_followers']}%")
    print(f"   Всего взаимодействий: {engagement['total_interactions']}")
    print(f"   Среднее действий на пост: {engagement['avg_interactions_per_post']}")
    
    print("\n ТОП-10 АКТИВНЫХ ПОЛЬЗОВАТЕЛЕЙ:")
    print("-"*55)
    print(f"{'#':<4} {'Имя':<30} {'Лайки':<8} {'Комм':<8} {'Баллы':<8}")
    print("-"*55)
    
    for idx, row in df.head(10).iterrows():
        name = row['full_name'][:28] if len(row['full_name']) > 28 else row['full_name']
        print(f"{idx+1:<4} {name:<30} {row['likes']:<8} {row['comments']:<8} {row['activity_score']:<8}")
    
    processor.export_to_csv(df)

if __name__ == "__main__":
    main()