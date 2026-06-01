from vk_api_client import VKApiClient
import config

class DataCollector:
    def __init__(self):
        self.api = VKApiClient()

    def calculate_engagement(self, total_likes, total_comments, members_count, posts_count):

        total_interactions = total_likes + total_comments
        
        if members_count and members_count > 0:
            er_by_followers = (total_interactions / (members_count * posts_count)) * 100
        else:
            er_by_followers = 0
        
        avg_interactions_per_post = total_interactions / posts_count if posts_count > 0 else 0
        avg_likes_per_post = total_likes / posts_count if posts_count > 0 else 0
        avg_comments_per_post = total_comments / posts_count if posts_count > 0 else 0
        
        return {
            'total_interactions': total_interactions,
            'er_by_followers': round(er_by_followers, 2),
            'avg_interactions_per_post': round(avg_interactions_per_post, 2),
            'avg_likes_per_post': round(avg_likes_per_post, 2),
            'avg_comments_per_post': round(avg_comments_per_post, 2)
        }

    def collect_activity_data(self, group_domain, posts_count=None):
        if posts_count is None:
            posts_count = config.DEFAULT_POSTS_COUNT

        print(f"\n Начало сбора данных из сообщества: {group_domain}")

        group_info = self.api.get_group_info(group_domain)
        if not group_info:
            print("   Ошибка: Сообщество не найдено.")
            return None, None
        
        members_count = group_info.get('members_count', 0)
        group_name = group_info.get('name', group_domain)
        print(f"   Сообщество: {group_name}")
        print(f"   Подписчиков: {members_count:,}")


        print(f"2. Загрузка {posts_count} постов...")
        posts = self.api.get_posts(group_domain, posts_count)
        if not posts:
            print("   Не удалось получить посты.")
            return None, None
        
        print(f"   Загружено постов: {len(posts)}")
        owner_id = posts[0]['owner_id']

  
        user_activity = {}
        user_actions = {}
        
  
        total_likes = 0
        total_comments = 0


        print("3. Сбор лайков и комментаторов по постам...")
        for idx, post in enumerate(posts, 1):
            post_id = post['id']
            

            post_likes = post.get('likes', {}).get('count', 0)
            post_comments = post.get('comments', {}).get('count', 0)
            
            total_likes += post_likes
            total_comments += post_comments
            
            print(f"   Пост {idx}/{len(posts)} (ID: {post_id})")
            print(f"      Лайков: {post_likes}, Комментариев: {post_comments}")


            likes = self.api.get_likes(owner_id, post_id)
            for user_id in likes:
                if user_id not in user_activity:
                    user_activity[user_id] = 0
                    user_actions[user_id] = {'likes': 0, 'comments': 0}
                user_activity[user_id] += config.LIKE_WEIGHT
                user_actions[user_id]['likes'] += 1


            commenters = self.api.get_comments(owner_id, post_id)
            for user_id in commenters:
                if user_id not in user_activity:
                    user_activity[user_id] = 0
                    user_actions[user_id] = {'likes': 0, 'comments': 0}
                user_activity[user_id] += config.COMMENT_WEIGHT
                user_actions[user_id]['comments'] += 1


        engagement = self.calculate_engagement(
            total_likes, 
            total_comments, 
            members_count, 
            len(posts)
        )
        
        print(f"   Всего взаимодействий: {engagement['total_interactions']}")
        print(f"   ER по подписчикам: {engagement['er_by_followers']}%")
        print(f"   Среднее действий на пост: {engagement['avg_interactions_per_post']}")


        sorted_users = sorted(user_activity.items(), key=lambda x: x[1], reverse=True)
        top_100_ids = [user_id for user_id, _ in sorted_users[:100]]
        
        user_info = self.api.get_user_info(top_100_ids)
        user_names = {}
        for info in user_info:
            user_names[info['id']] = f"{info.get('first_name', '')} {info.get('last_name', '')}".strip()

 
        results = []
        for user_id, score in user_activity.items():
            results.append({
                'user_id': user_id,
                'full_name': user_names.get(user_id, f"ID:{user_id}"),
                'likes': user_actions[user_id]['likes'],
                'comments': user_actions[user_id]['comments'],
                'activity_score': score
            })

        print(f"   Обработано пользователей: {len(results)}")
        
        return results, engagement, group_name