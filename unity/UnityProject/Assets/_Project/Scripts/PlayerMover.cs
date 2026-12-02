using UnityEngine;

namespace Lab01.AI
{
    public class PlayerMover : MonoBehaviour
    {
        public float Speed = 4f;

        private void Update()
        {
            var movement = new Vector3(Input.GetAxisRaw("Horizontal"), 0f, Input.GetAxisRaw("Vertical"));
            if (movement == Vector3.zero) return;

            movement.Normalize();
            transform.position += movement * Speed * Time.deltaTime;
            transform.rotation = Quaternion.LookRotation(movement);
        }
    }
}
