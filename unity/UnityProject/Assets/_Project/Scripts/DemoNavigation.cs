using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;
using UnityEngine.SceneManagement;

namespace Lab01.AI
{
    public class DemoNavigation : MonoBehaviour
    {
        void Awake(){var sources=new List<NavMeshBuildSource>();foreach(var c in FindObjectsOfType<Collider>()){if(c.isTrigger)continue;var s=new NavMeshBuildSource{shape=NavMeshBuildSourceShape.Box,transform=c.transform.localToWorldMatrix,size=c is BoxCollider b?b.size:Vector3.one,area=0};if(c is BoxCollider box)s.transform=box.transform.localToWorldMatrix*Matrix4x4.Translate(box.center);sources.Add(s);}var data=NavMeshBuilder.BuildNavMeshData(NavMesh.GetSettingsByID(0),sources,new Bounds(Vector3.up*2,new Vector3(24,8,24)),Vector3.zero,Quaternion.identity);if(data)NavMesh.AddNavMeshData(data);foreach(var a in FindObjectsOfType<NavMeshAgent>())a.Warp(a.transform.position);}
    }
    public class DemoUI : MonoBehaviour
    {
        GuardBrain guard;
        void Start(){guard=FindObjectOfType<GuardBrain>();}
        void Update(){if(guard&&Input.GetKeyDown(KeyCode.M))guard.SetMode(guard.Mode==BrainMode.FSM?BrainMode.BehaviorTree:BrainMode.FSM);}
        void OnGUI(){if(!guard)return;GUI.Box(new Rect(12,12,330,152),"ЛР1 · FSM и Behavior Tree");GUI.Label(new Rect(24,42,300,24),"Режим: "+guard.Mode+"    Состояние: "+guard.State);if(GUI.Button(new Rect(24,72,140,30),"FSM"))guard.SetMode(BrainMode.FSM);if(GUI.Button(new Rect(180,72,140,30),"Behavior Tree"))guard.SetMode(BrainMode.BehaviorTree);GUI.Label(new Rect(24,110,300,30),"Игрок: WASD/стрелки · M — смена режима");}
    }
}
