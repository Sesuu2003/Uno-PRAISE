from renderers import NullRenderer
from statebuffer import StateBuffer
from gamerenderer import ConsoleRenderer
from UNOworld import UNOEnvironment
from playeragent import PlayerAgent
import threading
import time

agent_finished_flag = False
event_render_ready = threading.Event()

turn_condition = threading.Condition()
stop_event = threading.Event()

def agent_thread(agent):
    for _ in range(10000):
        with turn_condition:
            while not stop_event.is_set() and not env.is_game_over() and not env.check_turn(agent.id):
                turn_condition.wait(timeout=0.2)
            if stop_event.is_set() or env.is_game_over():
                stop_event.set()
                turn_condition.notify_all()
                break
            agent.behave()
            if env.is_game_over():
                stop_event.set()
            turn_condition.notify_all()

def render_thread(renderer):
    while not stop_event.is_set():
        renderer.render()
        stop_event.wait(timeout=0.3)
    renderer.render()

if __name__ == '__main__':
    env = UNOEnvironment(2)
    agent1 = PlayerAgent(env)
    agent2 = PlayerAgent(env)
    # agent3 = PlayerAgent(env)
    # agent4 = PlayerAgent(env)

    renderer = ConsoleRenderer()
    statebuffer = StateBuffer(agent1.id, env)
    env.add_statebuffer(agent1.id, statebuffer)
    renderer.observe(statebuffer=statebuffer)

    #print("agent id is: ",agent1.id)

    thread_agent1 = threading.Thread(target=agent_thread, args=(agent1,))
    thread_agent2 = threading.Thread(target=agent_thread, args=(agent2,))
    # thread_agent3 = threading.Thread(target=agent_thread, args=(agent3, 3))
    # thread_agent4 = threading.Thread(target=agent_thread, args=(agent4, 4))

    thread_renderer = threading.Thread(target=render_thread, args=(renderer,))

    thread_renderer.start()
    thread_agent1.start()
    thread_agent2.start()
    # thread_agent3.start()
    # thread_agent4.start()

    thread_agent1.join()
    thread_agent2.join()
    # thread_agent3.join()
    # thread_agent4.join()
    thread_renderer.join()