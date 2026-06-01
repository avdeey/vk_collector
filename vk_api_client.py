import requests
import time
import config

class VKApiClient:
    def __init__(self):
        self.token = config.VK_SERVICE_TOKEN
        self.base_url = config.VK_API_BASE_URL
        self.api_version = config.VK_API_VERSION
        self.last_request_time = 0

    def _request(self, method, params=None):
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < config.REQUEST_DELAY:
            time.sleep(config.REQUEST_DELAY - time_since_last)

        url = f"{self.base_url}{method}"
        request_params = {
            'access_token': self.token,
            'v': self.api_version
        }
        if params:
            request_params.update(params)

        try:
            response = requests.get(url, params=request_params, timeout=30)
            self.last_request_time = time.time()
            data = response.json()

            if 'error' in data:
                raise Exception(f"API Error: {data['error'].get('error_msg', 'Unknown error')}")

            return data.get('response', {})
        except Exception as e:
            print(f"Ошибка запроса к {method}: {e}")
            return None

    def get_group_info(self, group_domain):
        params = {'group_id': group_domain, 'fields': 'members_count,name'}
        try:
            result = self._request('groups.getById', params)
            if isinstance(result, list) and len(result) > 0:
                return result[0]
            elif isinstance(result, dict) and 'groups' in result:
                groups = result.get('groups', [])
                return groups[0] if groups else None
            elif isinstance(result, dict) and 'id' in result:
                return result
            return None
        except:
            return None

    def get_posts(self, domain, count):
        params = {
            'domain': domain,
            'count': min(count, 100)
        }
        result = self._request('wall.get', params)
        if result:
            return result.get('items', [])
        return []

    def get_likes(self, owner_id, post_id):
        all_likes = []
        offset = 0
        count_per_request = 1000
        
        while True:
            params = {
                'type': 'post',
                'owner_id': owner_id,
                'item_id': post_id,
                'count': count_per_request,
                'offset': offset
            }
            try:
                result = self._request('likes.getList', params)
                if not result:
                    break
                items = result.get('items', [])
                if not items:
                    break
                all_likes.extend(items)
                
                if len(items) < count_per_request:
                    break
                    
                offset += count_per_request
                time.sleep(0.2)
            except:
                break
        
        return all_likes

    def get_comments(self, owner_id, post_id):
        all_commenters = []
        offset = 0
        count_per_request = 100
        
        while True:
            params = {
                'owner_id': owner_id,
                'post_id': post_id,
                'count': count_per_request,
                'offset': offset
            }
            try:
                result = self._request('wall.getComments', params)
                if not result:
                    break
                items = result.get('items', [])
                if not items:
                    break
                    
                for item in items:
                    if 'from_id' in item:
                        all_commenters.append(item['from_id'])
                
                if len(items) < count_per_request:
                    break
                    
                offset += count_per_request
                time.sleep(0.2)
            except:
                break
        
        return all_commenters

    def get_user_info(self, user_ids):
        if not user_ids:
            return []
        if isinstance(user_ids, list):
            all_results = []
            for i in range(0, len(user_ids), 100):
                batch = user_ids[i:i+100]
                batch_str = ','.join(str(uid) for uid in batch)
                params = {'user_ids': batch_str, 'fields': 'first_name,last_name,deactivated'}
                try:
                    result = self._request('users.get', params)
                    if isinstance(result, list):
                        all_results.extend(result)
                except:
                    pass
            return all_results
        return []