import json
import sseclient
import requests

WIKI_URL = "https://stream.wikimedia.org/v2/stream/recentchange"

def is_bot(data):
    return data.get('bot', False)

def calc_length_change(data):
    old = data.get('length', {}).get('old', 0)
    new = data.get('length', {}).get('new', 0)
    return new - old

def get_event_fields(data):
    return {
        'timestamp': data.get('timestamp'),
        'user': data.get('user'),
        'title': data.get('title'),
        'comment': data.get('comment', ''),
        'length_change': calc_length_change(data),
        'wiki': data.get('wiki'),
    }

def stream_wikipedia_changes(max_events=None):
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    try:
        print(f"Connecting to {WIKI_URL}")
        response = requests.get(WIKI_URL, stream=True, headers=headers, timeout=None)
        response.raise_for_status()
        
        client = sseclient.SSEClient(response)
        total = 0
        valid = 0
        
        for event in client.events():
            if event.event == 'message':
                try:
                    data = json.loads(event.data)
                    total += 1
                    
                    if is_bot(data):
                        continue
                    
                    change = calc_length_change(data)
                    if change == 0:
                        continue
                    
                    event_data = get_event_fields(data)
                    valid += 1
                    
                    yield event_data
                    
                    if max_events and valid >= max_events:
                        print(f"Processed {total} events, captured {valid} valid")
                        break
                        
                except json.JSONDecodeError:
                    continue
                    
    except requests.exceptions.RequestException as e:
        print(f"Connection error: {e}")
    except KeyboardInterrupt:
        print("Stopped")