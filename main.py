import sys
from data_ingestion import stream_wikipedia_changes
from data_processing import WikipediaEventProcessor

print('Starting Wikipedia Event Ingestion...')
max_events = None
if len(sys.argv) > 1:
    max_events = int(sys.argv[1])

processor = WikipediaEventProcessor('wikipedia_events.db')

try:
    for event in stream_wikipedia_changes(max_events):
        processor.add(event)
except KeyboardInterrupt:
    print("\nStopped")
finally:
    processor.save()
    processor.close()
