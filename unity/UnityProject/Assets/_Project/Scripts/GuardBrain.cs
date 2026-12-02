using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;

namespace Lab01.AI
{
    public enum GuardState { Patrol, Alert, Chase, Attack, Search }
    public enum BrainMode { FSM, BehaviorTree }

    public class GuardBrain : MonoBehaviour
    {
        public BrainMode Mode;
        public Transform Player;
        public Transform[] Waypoints;
        public float ViewDistance = 10f;
        public float FieldOfView = 60f;
        public float AttackDistance = 1.5f;
        public LayerMask Obstacles;
        public GuardState State { get; private set; }
        public readonly List<string> History = new List<string>();
        NavMeshAgent agent;
        float seen, lost, search;
        Vector3 lastKnown;
        int waypoint;
        void Awake() { agent=GetComponent<NavMeshAgent>(); State=GuardState.Patrol; }
        void Update()
        {
            bool visible=CanSee();
            seen=visible?seen+Time.deltaTime:0f;
            if(visible){lost=0;lastKnown=Player.position;} else if(State==GuardState.Chase||State==GuardState.Attack)lost+=Time.deltaTime;
            if(State==GuardState.Search) search+=Time.deltaTime;
            var next=Mode==BrainMode.FSM?DecideFSM(visible):DecideBT(visible);
            if(next!=State){History.Add(State+" -> "+next);State=next;if(next==GuardState.Search)search=0;}
            Act(visible);
        }
        public bool CanSee()
        {
            if(!Player)return false;
            Vector3 origin=transform.position+Vector3.up, delta=Player.position-origin;
            if(delta.magnitude>ViewDistance||Vector3.Angle(transform.forward,delta)>FieldOfView*.5f)return false;
            return !Physics.Raycast(origin,delta.normalized,delta.magnitude,Obstacles);
        }
        GuardState DecideFSM(bool v)
        {
            bool confirmed=seen>=1f||State==GuardState.Chase||State==GuardState.Attack||State==GuardState.Search;
            if(v)return confirmed?(Vector3.Distance(transform.position,Player.position)<=AttackDistance?GuardState.Attack:GuardState.Chase):GuardState.Alert;
            if(State==GuardState.Alert)return GuardState.Patrol;
            if(State==GuardState.Chase||State==GuardState.Attack)return lost>=3?GuardState.Search:GuardState.Chase;
            if(State==GuardState.Search)return search>=10?GuardState.Patrol:GuardState.Search;
            return GuardState.Patrol;
        }
        GuardState DecideBT(bool v)
        {
            if(v&&seen>=1f&&Vector3.Distance(transform.position,Player.position)<=AttackDistance)return GuardState.Attack;
            if(v&&(seen>=1f||State==GuardState.Chase||State==GuardState.Attack||State==GuardState.Search))return GuardState.Chase;
            if(v)return GuardState.Alert;
            if(State==GuardState.Alert)return GuardState.Patrol;
            if((State==GuardState.Chase||State==GuardState.Attack)&&lost>=3)return GuardState.Search;
            if(State==GuardState.Search&&search<10)return GuardState.Search;
            return GuardState.Patrol;
        }
        void Act(bool visible)
        {
            if(State==GuardState.Patrol&&Waypoints.Length>0){if(!agent.pathPending&&agent.remainingDistance<.4f){waypoint=(waypoint+1)%Waypoints.Length;agent.SetDestination(Waypoints[waypoint].position);}}
            else if(State==GuardState.Chase||State==GuardState.Search)agent.SetDestination(visible?Player.position:lastKnown);
            else agent.ResetPath();
            if(State==GuardState.Alert||State==GuardState.Attack)Face(Player.position);
            if(State==GuardState.Search&&Vector3.Distance(transform.position,lastKnown)<.7f)transform.Rotate(Vector3.up,60*Time.deltaTime);
        }
        void Face(Vector3 p){var d=p-transform.position;d.y=0;if(d.sqrMagnitude>.01f)transform.rotation=Quaternion.RotateTowards(transform.rotation,Quaternion.LookRotation(d),180*Time.deltaTime);}
        public void HearNoise(Vector3 point){lastKnown=point;if(State==GuardState.Patrol)History.Add("Noise investigated at "+point);}
        public void SetMode(BrainMode mode){Mode=mode;State=GuardState.Patrol;seen=lost=search=0;History.Add("Mode: "+mode);}
    }
    public class PlayerMover : MonoBehaviour
    {
        public float Speed=4;
        void Update(){var v=new Vector3(Input.GetAxisRaw("Horizontal"),0,Input.GetAxisRaw("Vertical")).normalized;transform.position+=v*Speed*Time.deltaTime;if(v.sqrMagnitude>.01f)transform.rotation=Quaternion.LookRotation(v);}
    }
}
