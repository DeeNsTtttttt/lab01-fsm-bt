using UnityEngine;

namespace Lab01.AI
{
    public class DemoUI : MonoBehaviour
    {
        private GuardBrain guard;

        private void Start() => guard = FindFirstObjectByType<GuardBrain>();

        private void Update()
        {
            if (guard && Input.GetKeyDown(KeyCode.M))
                guard.SetMode(guard.Mode == BrainMode.FSM ? BrainMode.BehaviorTree : BrainMode.FSM);
        }

        private void OnGUI()
        {
            if (!guard) return;

            GUI.Box(new Rect(12, 12, 330, 152), "ЛР1 · FSM и Behavior Tree");
            GUI.Label(new Rect(24, 42, 300, 24), $"Режим: {guard.Mode}    Состояние: {guard.State}");
            if (GUI.Button(new Rect(24, 72, 140, 30), "FSM")) guard.SetMode(BrainMode.FSM);
            if (GUI.Button(new Rect(180, 72, 140, 30), "Behavior Tree")) guard.SetMode(BrainMode.BehaviorTree);
            GUI.Label(new Rect(24, 110, 300, 30), "Игрок: WASD/стрелки · M — смена режима");
        }
    }
}
