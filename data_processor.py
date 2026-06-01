import pandas as pd

class DataProcessor:
    @staticmethod
    def create_dataframe(results):

        df = pd.DataFrame(results)
        df = df.sort_values('activity_score', ascending=False).reset_index(drop=True)
        return df

    @staticmethod
    def export_to_csv(df, filename='user_activity_rating.csv'):
 
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"\nРезультаты экспортированы в файл: {filename}")
        return filename

    @staticmethod
    def print_summary(df, engagement=None):
 
        print("\n" + "="*60)
        print("СВОДНАЯ СТАТИСТИКА АКТИВНОСТИ")
        print("="*60)
        print(f"Всего уникальных пользователей: {len(df)}")
        print(f"Всего лайков: {df['likes'].sum()}")
        print(f"Всего комментариев: {df['comments'].sum()}")
        print(f"Средний балл активности: {df['activity_score'].mean():.2f}")
        print(f"Максимальный балл активности: {df['activity_score'].max()}")
        
  
        if engagement:
            print("\n  ВОВЛЕЧЕННОСТЬ АУДИТОРИИ:")
            print(f"   Всего взаимодействий: {engagement['total_interactions']}")
            print(f"   Коэффициент вовлеченности (ER): {engagement['er_by_followers']}%")
            print(f"   Среднее действий на пост: {engagement['avg_interactions_per_post']}")
            print(f"   Среднее лайков на пост: {engagement['avg_likes_per_post']}")
            print(f"   Среднее комментариев на пост: {engagement['avg_comments_per_post']}")

        print("\n ТОП-10 АКТИВНЫХ ПОЛЬЗОВАТЕЛЕЙ:")
        print("-" * 55)
        print(f"{'#':<4} {'Имя':<30} {'Лайки':<8} {'Комм':<8} {'Баллы':<8}")
        print("-" * 55)
        for idx, row in df.head(10).iterrows():
            name = row['full_name'][:28] if len(row['full_name']) > 28 else row['full_name']
            print(f"{idx+1:<4} {name:<30} {row['likes']:<8} {row['comments']:<8} {row['activity_score']:<8}")