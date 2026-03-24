"""
Visualization Module
Make your dice look pretty, because they deserve it.

(Or terrifying. Also acceptable.)
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from typing import List, Optional, Tuple

from dice_shapes import DiceShape
from physics_sim import DiceRoller, quick_fairness_test


def plot_3d_dice(dice: DiceShape, title: str = "", figsize: Tuple[int, int] = (8, 8),
                 save_path: Optional[str] = None) -> plt.Figure:
    """
    Plot a 3D representation of the dice.

    Args:
        dice: The DiceShape to plot
        title: Title for the plot
        figsize: Figure size
        save_path: Path to save the figure (optional)

    Returns:
        matplotlib Figure object
    """
    fig = plt.figure(figsize=figsize)
    ax = fig.add_subplot(111, projection='3d')

    # Plot vertices
    ax.scatter(dice.vertices[:, 0], dice.vertices[:, 1], dice.vertices[:, 2],
              c='red', s=50, alpha=0.6, label='Vertices')

    # Plot hull faces
    vertices = dice.vertices
    faces = dice.faces

    # Create list of face polygons
    face_polys = []
    for face_idx in faces:
        face_vertices = vertices[face_idx]
        face_polys.append(face_vertices)

    # Plot faces with transparency
    poly_collection = Poly3DCollection(face_polys, alpha=0.3, edgecolor='black', facecolor='cyan')
    ax.add_collection3d(poly_collection)

    # Set labels and title
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')

    if title:
        ax.set_title(title, fontsize=14, fontweight='bold')
    else:
        ax.set_title(str(dice), fontsize=14, fontweight='bold')

    # Set equal aspect ratio and limits
    max_range = np.array([
        dice.vertices[:, 0].max() - dice.vertices[:, 0].min(),
        dice.vertices[:, 1].max() - dice.vertices[:, 1].min(),
        dice.vertices[:, 2].max() - dice.vertices[:, 2].min(),
    ]).max() / 2.0

    mid_x = (dice.vertices[:, 0].max() + dice.vertices[:, 0].min()) * 0.5
    mid_y = (dice.vertices[:, 1].max() + dice.vertices[:, 1].min()) * 0.5
    mid_z = (dice.vertices[:, 2].max() + dice.vertices[:, 2].min()) * 0.5

    ax.set_xlim(mid_x - max_range, mid_x + max_range)
    ax.set_ylim(mid_y - max_range, mid_y + max_range)
    ax.set_zlim(mid_z - max_range, mid_z + max_range)

    ax.legend()

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Saved 3D plot to {save_path}")

    return fig


def plot_fairness(dice: DiceShape, num_rolls: int = 1000, title: str = "",
                 save_path: Optional[str] = None) -> plt.Figure:
    """
    Plot the fairness of a die by simulating many rolls.

    Args:
        dice: The DiceShape to test
        num_rolls: Number of rolls to simulate
        title: Title for the plot
        save_path: Path to save the figure (optional)

    Returns:
        matplotlib Figure object
    """
    results = quick_fairness_test(dice, num_rolls=num_rolls)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Plot 1: Probability distribution
    ax = axes[0]
    faces = np.arange(dice.num_faces)
    probs = results['probabilities']
    uniform = np.ones(dice.num_faces) * results['uniform_expected']

    x_pos = np.arange(len(faces))
    width = 0.35

    ax.bar(x_pos - width/2, probs, width, label='Actual', alpha=0.7)
    ax.bar(x_pos + width/2, uniform, width, label='Expected (uniform)', alpha=0.7)

    ax.set_xlabel('Face Index', fontsize=12)
    ax.set_ylabel('Probability', fontsize=12)
    ax.set_title('Probability Distribution', fontsize=12, fontweight='bold')
    ax.set_xticks(x_pos)
    ax.set_xticklabels([str(i) for i in faces])
    ax.legend()
    ax.grid(axis='y', alpha=0.3)

    # Plot 2: Statistics
    ax = axes[1]
    ax.axis('off')

    stats_text = f"""
    DIE STATISTICS
    {'='*40}
    Name: {dice.name}
    Vertices: {dice.num_vertices}
    Faces: {dice.num_faces}

    FAIRNESS METRICS
    {'='*40}
    Rolls: {num_rolls}
    Max Deviation: {results['max_deviation']:.4f}
    Chi-squared: {results['chi_squared']:.4f}

    Face Probabilities:
    {'='*40}
    """

    for i, prob in enumerate(probs):
        stats_text += f"\n    Face {i:2d}: {prob:.4f} (expected: {results['uniform_expected']:.4f})"

    ax.text(0.1, 0.9, stats_text, transform=ax.transAxes,
           fontsize=10, verticalalignment='top', family='monospace',
           bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    if title:
        fig.suptitle(title, fontsize=14, fontweight='bold')
    else:
        fig.suptitle(f"Fairness Analysis: {dice.name}", fontsize=14, fontweight='bold')

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Saved fairness plot to {save_path}")

    return fig


def plot_comparison(dice_list: List[DiceShape], labels: List[str],
                   num_rolls: int = 1000, title: str = "",
                   save_path: Optional[str] = None) -> plt.Figure:
    """
    Compare multiple dice on the same plot.

    Args:
        dice_list: List of DiceShape objects
        labels: Labels for each die
        num_rolls: Number of rolls per die
        title: Title for the plot
        save_path: Path to save the figure (optional)

    Returns:
        matplotlib Figure object
    """
    assert len(dice_list) == len(labels)

    fig, ax = plt.subplots(figsize=(12, 6))

    # Get results for all dice
    all_results = []
    max_faces = max(d.num_faces for d in dice_list)

    for dice in dice_list:
        results = quick_fairness_test(dice, num_rolls=num_rolls)
        all_results.append(results)

    # Plot
    x_offset = 0
    bar_width = 0.8 / len(dice_list)

    for dice_idx, (dice, label, results) in enumerate(zip(dice_list, labels, all_results)):
        x_pos = np.arange(dice.num_faces) + x_offset
        probs = results['probabilities']
        ax.bar(x_pos, probs, bar_width, label=label, alpha=0.7)
        x_offset += bar_width

    ax.set_xlabel('Face Index', fontsize=12)
    ax.set_ylabel('Probability', fontsize=12)
    ax.set_title('Die Comparison', fontsize=12, fontweight='bold')
    ax.legend()
    ax.grid(axis='y', alpha=0.3)

    if title:
        fig.suptitle(title, fontsize=14, fontweight='bold')

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Saved comparison plot to {save_path}")

    return fig


def plot_optimization_history(history: dict, save_path: Optional[str] = None) -> plt.Figure:
    """
    Plot optimization history (if available).

    This is a placeholder - would need more detailed history tracking
    to plot iteration-by-iteration progress.

    Args:
        history: Optimization history dict
        save_path: Path to save the figure (optional)

    Returns:
        matplotlib Figure object
    """
    fig, ax = plt.subplots(figsize=(10, 6))

    # For now, just show final metrics
    ax.axis('off')

    text = f"""
    OPTIMIZATION RESULTS
    {'='*50}
    Final Fitness: {history.get('final_fitness', 'N/A'):.6f}
    Evaluations: {history.get('num_evaluations', 'N/A')}
    Success: {history.get('success', 'N/A')}
    Message: {history.get('message', 'N/A')}
    """

    ax.text(0.1, 0.9, text, transform=ax.transAxes,
           fontsize=11, verticalalignment='top', family='monospace',
           bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7))

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Saved optimization history to {save_path}")

    return fig
