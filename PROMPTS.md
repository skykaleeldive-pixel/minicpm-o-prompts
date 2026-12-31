# Assistant and test prompts

## Browser instruction for microphone turns

> Answer the spoken question in the same language as the speaker. Use English if uncertain.

## Experimental duplex benchmark instruction

> Streaming Speech Conversation. Listen carefully and answer the spoken question in English.

## Individual tests

| Input | Prompt | Check |
|---|---|---|
| Audio fixture or live mic | What is seven plus eight? Say only the answer. | Expect 15. |
| Text or speech | Say exactly: Hello, the local speaker test is working. | Compare the words and listen for pauses or distortion. |
| Webcam | In ten words describe the scene. | Compare with the current view. |
| Webcam with a large red test rectangle | What color is the large rectangle in the center? Reply with one English word. | Expect red. |

## Combined voice and vision

Place a colored rectangle in the camera view and ask aloud.

> What color is the large rectangle in the center? Answer with one word.

Change the color and repeat to check that the assistant uses a fresh frame.

## Suggested screen sharing checks

Open a harmless test page with a large random word. Repeat with a tab, a window and a desktop. Change the word between turns.

> Read only the large word in the middle of the shared screen. If it is unclear, say unclear.

With both sources active, show a different object to the camera.

> Read the word on the left and name the object on the right. Say which part you cannot see if either is missing.
