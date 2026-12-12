import json
from pathlib import Path
from statistics import mean

from agent import Agent
from core.environment import Warehouse, Config


# Khai báo các bản đồ tự tạo
CUSTOM_MAPS = {
    "detour": [
        "S#P",
        "...",
        "..G",
    ],

    "narrow": [
        "S..#..P",
        "...#...",
        ".......",
        "...#...",
        "..G#...",
    ],

    "early_goal": [
        "S.G.P",
    ],
}


# Số bước tối ưu khi không có trượt
EXPECTED_STEPS = {
    "detour": 6,
    "narrow": 18,
    "early_goal": 6,
}


# Các tham số thực nghiệm
SLIP_VALUES = [0, 0.1, 0.2, 0.4]
NUM_SEEDS = 10
MAX_STEPS = 100


# Chạy một lượt chơi
def run_episode(map_name, grid, seed, slip):

    config = Config(
        slip_probability=slip,
        max_steps=MAX_STEPS
    )

    env = Warehouse(
        map_name=map_name,
        grid=grid,
        seed=seed,
        config=config
    )

    agent = Agent()

    obs = env.reset()
    agent.reset(obs)

    done = False

    while not done:
        action = agent.act(obs)
        obs, reward, done, info = env.step(action)

    return {
        "map": map_name,
        "seed": seed,
        "success": info["success"],
        "steps": info["steps"],
        "total_reward": round(info["total_reward"], 3)
    }


# Đánh giá trên các bản đồ tự tạo
def evaluate_custom(slip):

    results = []

    for map_name, grid in CUSTOM_MAPS.items():

        for seed in range(NUM_SEEDS):

            result = run_episode(
                map_name,
                grid,
                seed,
                slip
            )

            # Kiểm tra đường đi tối ưu khi slip = 0
            if slip == 0:
                assert result["success"], result
                assert result["steps"] == EXPECTED_STEPS[map_name], result

            results.append(result)

    successful_steps = [
        result["steps"]
        for result in results
        if result["success"]
    ]

    return {
        "episodes": len(results),

        "maps": list(CUSTOM_MAPS),

        "grids": CUSTOM_MAPS,

        "slip_probability": slip,

        "success_rate": round(
            len(successful_steps) / len(results), 4
        ),

        "mean_reward": round(
            mean(result["total_reward"] for result in results), 3
        ),

        "mean_steps": round(
            mean(result["steps"] for result in results), 2
        ),

        "mean_steps_successful": (
            round(mean(successful_steps), 2)
            if successful_steps else None
        ),

        "results": results
    }


# Chạy toàn bộ thực nghiệm và lưu kết quả
def main():

    output_dir = Path("results")
    output_dir.mkdir(exist_ok=True)

    for slip in SLIP_VALUES:

        report = evaluate_custom(slip)

        output_file = output_dir / f"astar_custom_slip_{slip}.json"

        output_file.write_text(
            json.dumps(report, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

        print("=" * 50)
        print(f"Slip probability: {slip}")
        print(f"Episodes: {report['episodes']}")
        print(f"Success rate: {report['success_rate'] * 100:.2f}%")
        print(f"Mean reward: {report['mean_reward']}")
        print(f"Mean steps: {report['mean_steps']}")
        print(
            f"Mean steps successful: "
            f"{report['mean_steps_successful']}"
        )
        print(f"Saved: {output_file}")


if __name__ == "__main__":
    main()