"""
Enhanced Smart Water Tank CPS Simulation
=========================================

This enhanced version demonstrates more dramatic attack effects
for clearer visualization of cyberattack impacts and tolerance benefits.
"""

import numpy as np
import matplotlib.pyplot as plt
from dataclasses import dataclass
from typing import List, Tuple
from enum import Enum
import warnings
warnings.filterwarnings('ignore')

# =============================================================================
# ENHANCED SIMULATION WITH MORE DRAMATIC EFFECTS
# =============================================================================

@dataclass
class TankParams:
    tank_area: float = 1.0          # Smaller tank = faster response
    max_level: float = 2.0
    min_level: float = 0.3
    setpoint: float = 1.0
    hysteresis: float = 0.05
    inlet_flow: float = 0.05        # Higher flow rate
    outlet_flow_base: float = 0.02

class WaterTankEnhanced:
    def __init__(self, params: TankParams, initial_level: float = 1.0):
        self.params = params
        self.level = initial_level
        
    def update(self, pump_on: bool, dt: float) -> float:
        inlet = self.params.inlet_flow if pump_on else 0.0
        outlet = self.params.outlet_flow_base * (0.8 + 0.4 * np.random.random())
        dh = (inlet - outlet) / self.params.tank_area * dt
        self.level = np.clip(self.level + dh, 0.0, self.params.max_level)
        return self.level

def run_enhanced_simulation():
    """Run enhanced simulation with dramatic attack effects"""
    
    params = TankParams()
    dt = 0.05
    total_time = 200.0
    attack_start = 60.0
    attack_end = 140.0
    
    # Results storage
    results = {}
    
    for scenario in ['normal', 'attack_no_tol', 'attack_with_tol']:
        tank = WaterTankEnhanced(params, initial_level=1.0)
        
        times = []
        levels = []
        sensed = []
        pumps = []
        
        t = 0.0
        pump_on = False
        prev_readings = [1.0, 1.0, 1.0]  # For TMR
        
        while t < total_time:
            actual_level = tank.level
            is_attack = attack_start <= t <= attack_end
            
            # Sensor readings (3 sensors for TMR)
            if scenario == 'normal':
                readings = [actual_level + np.random.normal(0, 0.01) for _ in range(3)]
            elif scenario == 'attack_no_tol':
                if is_attack:
                    # All readings spoofed to low value
                    readings = [0.3 + np.random.normal(0, 0.01) for _ in range(3)]
                else:
                    readings = [actual_level + np.random.normal(0, 0.01) for _ in range(3)]
            else:  # attack_with_tol
                if is_attack:
                    # Only one sensor spoofed, TMR will detect
                    readings = [
                        0.3,  # Spoofed
                        actual_level + np.random.normal(0, 0.01),  # Good
                        actual_level + np.random.normal(0, 0.01)   # Good
                    ]
                else:
                    readings = [actual_level + np.random.normal(0, 0.01) for _ in range(3)]
            
            # Apply tolerance (TMR voting) if enabled
            if scenario == 'attack_with_tol':
                # TMR: median voting
                sorted_r = sorted(readings)
                median = sorted_r[1]
                # Check if readings agree
                tolerance = 0.15
                good_readings = [r for r in readings if abs(r - median) < tolerance]
                if len(good_readings) >= 2:
                    sensed_level = np.mean(good_readings)
                else:
                    # Fallback to previous good value
                    sensed_level = np.mean(prev_readings)
                prev_readings = good_readings if len(good_readings) >= 2 else prev_readings
            else:
                # No tolerance - use potentially bad readings
                sensed_level = np.mean(readings)
            
            # Controller
            if sensed_level < params.setpoint - params.hysteresis:
                pump_on = True
            elif sensed_level > params.setpoint + params.hysteresis:
                pump_on = False
            
            # Update physical system
            tank.update(pump_on, dt)
            
            times.append(t)
            levels.append(actual_level)
            sensed.append(sensed_level)
            pumps.append(1 if pump_on else 0)
            
            t += dt
        
        results[scenario] = {
            'times': np.array(times),
            'levels': np.array(levels),
            'sensed': np.array(sensed),
            'pumps': np.array(pumps)
        }
    
    return results, params, attack_start, attack_end

def create_comprehensive_plot(results, params, attack_start, attack_end):
    """Create comprehensive comparison plot"""
    
    fig = plt.figure(figsize=(16, 12))
    
    scenarios = ['normal', 'attack_no_tol', 'attack_with_tol']
    titles = [
        'Normal Operation (Baseline)',
        'Sensor Spoofing Attack - NO Tolerance',
        'Sensor Spoofing Attack - WITH TMR Tolerance'
    ]
    colors = ['green', 'red', 'blue']
    
    for idx, (scenario, title, color) in enumerate(zip(scenarios, titles, colors)):
        data = results[scenario]
        t = data['times']
        
        # Row 1: Water levels
        ax1 = plt.subplot(3, 3, idx + 1)
        
        # Highlight attack period
        ax1.axvspan(attack_start, attack_end, alpha=0.2, color='red', label='Attack Period')
        
        # Plot levels
        ax1.plot(t, data['levels'], color, linewidth=2, label='Actual Level')
        ax1.plot(t, data['sensed'], 'orange', linewidth=1, linestyle='--', alpha=0.7, label='Sensed Level')
        
        # Reference lines
        ax1.axhline(y=params.setpoint, color='black', linestyle=':', linewidth=1.5, label='Setpoint')
        ax1.axhline(y=params.max_level, color='red', linestyle='--', linewidth=1, alpha=0.5, label='Max Level')
        ax1.axhline(y=params.min_level, color='orange', linestyle='--', linewidth=1, alpha=0.5, label='Min Level')
        
        ax1.set_ylabel('Water Level (m)', fontsize=10)
        ax1.set_title(title, fontsize=11, fontweight='bold')
        ax1.set_ylim([0, params.max_level + 0.3])
        ax1.grid(True, alpha=0.3)
        ax1.legend(loc='upper right', fontsize=7)
        
        if idx == 0:
            ax1.set_ylabel('Water Level (m)', fontsize=10)
        
        # Row 2: Pump activity
        ax2 = plt.subplot(3, 3, idx + 4)
        ax2.axvspan(attack_start, attack_end, alpha=0.2, color='red')
        ax2.fill_between(t, 0, data['pumps'], step='post', alpha=0.6, color=color)
        ax2.set_ylabel('Pump State', fontsize=10)
        ax2.set_ylim([-0.1, 1.2])
        ax2.set_yticks([0, 1])
        ax2.set_yticklabels(['OFF', 'ON'])
        ax2.grid(True, alpha=0.3)
        
        # Row 3: Level error
        ax3 = plt.subplot(3, 3, idx + 7)
        error = data['levels'] - params.setpoint
        ax3.axvspan(attack_start, attack_end, alpha=0.2, color='red')
        ax3.plot(t, error, color, linewidth=1.5)
        ax3.axhline(y=0, color='black', linestyle=':')
        ax3.fill_between(t, 0, error, where=(error > 0), alpha=0.3, color='red')
        ax3.fill_between(t, 0, error, where=(error < 0), alpha=0.3, color='blue')
        ax3.set_xlabel('Time (seconds)', fontsize=10)
        ax3.set_ylabel('Level Error (m)', fontsize=10)
        ax3.grid(True, alpha=0.3)
    
    plt.suptitle('Smart Water Tank CPS: Cyberattack Tolerance Comparison\n'
                 'Demonstrating effectiveness of Triple Modular Redundancy (TMR) against Sensor Spoofing',
                 fontsize=14, fontweight='bold', y=0.98)
    
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig('/Users/yash/Desktop/CPS ASSIGNMENTS/comprehensive_comparison.png', dpi=150, bbox_inches='tight')
    print("Saved: comprehensive_comparison.png")
    plt.show()

def create_metrics_visualization(results, params, attack_start, attack_end):
    """Create visual metrics comparison"""
    
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    
    scenarios = ['normal', 'attack_no_tol', 'attack_with_tol']
    labels = ['Normal', 'Attack\n(No Tolerance)', 'Attack\n(With TMR)']
    colors = ['green', 'red', 'blue']
    
    # Calculate metrics
    metrics = {}
    for s in scenarios:
        data = results[s]
        levels = data['levels']
        attack_mask = (data['times'] >= attack_start) & (data['times'] <= attack_end)
        
        metrics[s] = {
            'mean_error': np.mean(np.abs(levels - params.setpoint)),
            'max_level': np.max(levels),
            'attack_mean_error': np.mean(np.abs(levels[attack_mask] - params.setpoint)),
            'overflow_risk': np.sum(levels > params.max_level - 0.2) / len(levels) * 100,
            'pump_on_time': np.sum(data['pumps']) / len(data['pumps']) * 100
        }
    
    # Plot 1: Mean Error
    ax1 = axes[0, 0]
    values = [metrics[s]['mean_error'] for s in scenarios]
    bars = ax1.bar(labels, values, color=colors, alpha=0.7, edgecolor='black')
    ax1.set_ylabel('Mean Absolute Error (m)')
    ax1.set_title('Overall Control Error', fontweight='bold')
    ax1.set_ylim([0, max(values) * 1.3])
    for bar, val in zip(bars, values):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01, 
                f'{val:.3f}', ha='center', va='bottom', fontsize=10)
    
    # Plot 2: Max Level Reached
    ax2 = axes[0, 1]
    values = [metrics[s]['max_level'] for s in scenarios]
    bars = ax2.bar(labels, values, color=colors, alpha=0.7, edgecolor='black')
    ax2.axhline(y=params.max_level, color='red', linestyle='--', label='Max Safe Level')
    ax2.set_ylabel('Maximum Level Reached (m)')
    ax2.set_title('Peak Water Level', fontweight='bold')
    ax2.legend()
    for bar, val in zip(bars, values):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02, 
                f'{val:.2f}', ha='center', va='bottom', fontsize=10)
    
    # Plot 3: Error During Attack Period
    ax3 = axes[1, 0]
    values = [metrics[s]['attack_mean_error'] for s in scenarios]
    bars = ax3.bar(labels, values, color=colors, alpha=0.7, edgecolor='black')
    ax3.set_ylabel('Mean Error During Attack (m)')
    ax3.set_title('Control Error During Attack Period', fontweight='bold')
    for bar, val in zip(bars, values):
        ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01, 
                f'{val:.3f}', ha='center', va='bottom', fontsize=10)
    
    # Plot 4: Pump Activity
    ax4 = axes[1, 1]
    values = [metrics[s]['pump_on_time'] for s in scenarios]
    bars = ax4.bar(labels, values, color=colors, alpha=0.7, edgecolor='black')
    ax4.set_ylabel('Pump ON Time (%)')
    ax4.set_title('Pump Activity (Energy Usage)', fontweight='bold')
    for bar, val in zip(bars, values):
        ax4.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1, 
                f'{val:.1f}%', ha='center', va='bottom', fontsize=10)
    
    plt.suptitle('Performance Metrics Comparison\nImpact of Cyberattack and Tolerance Mechanisms',
                 fontsize=13, fontweight='bold')
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig('/Users/yash/Desktop/CPS ASSIGNMENTS/metrics_comparison.png', dpi=150, bbox_inches='tight')
    print("Saved: metrics_comparison.png")
    plt.show()

def create_attack_timeline(results, params, attack_start, attack_end):
    """Create detailed attack timeline visualization"""
    
    fig, ax = plt.subplots(figsize=(14, 6))
    
    t = results['normal']['times']
    
    # Plot all scenarios
    ax.plot(t, results['normal']['levels'], 'g-', linewidth=2, label='Normal Operation')
    ax.plot(t, results['attack_no_tol']['levels'], 'r-', linewidth=2, label='Under Attack (No Protection)')
    ax.plot(t, results['attack_with_tol']['levels'], 'b-', linewidth=2, label='Under Attack (TMR Protected)')
    
    # Attack period
    ax.axvspan(attack_start, attack_end, alpha=0.15, color='red', label='Attack Period')
    
    # Reference lines
    ax.axhline(y=params.setpoint, color='black', linestyle=':', linewidth=2, label='Setpoint')
    ax.axhline(y=params.max_level, color='red', linestyle='--', linewidth=1.5, alpha=0.7)
    ax.axhline(y=params.min_level, color='orange', linestyle='--', linewidth=1.5, alpha=0.7)
    
    # Annotations
    ax.annotate('ATTACK\nSTARTS', xy=(attack_start, params.setpoint), 
                xytext=(attack_start-15, params.setpoint+0.6),
                arrowprops=dict(arrowstyle='->', color='red', lw=2),
                fontsize=10, color='red', fontweight='bold')
    
    ax.annotate('ATTACK\nENDS', xy=(attack_end, params.setpoint), 
                xytext=(attack_end+5, params.setpoint+0.6),
                arrowprops=dict(arrowstyle='->', color='red', lw=2),
                fontsize=10, color='red', fontweight='bold')
    
    # Max level annotation
    ax.annotate('MAX SAFE LEVEL', xy=(180, params.max_level), 
                xytext=(180, params.max_level+0.1),
                fontsize=9, color='red', ha='center')
    
    ax.set_xlabel('Time (seconds)', fontsize=12)
    ax.set_ylabel('Water Level (meters)', fontsize=12)
    ax.set_title('Water Level Response Under Sensor Spoofing Attack\n'
                 'Comparing Unprotected vs TMR-Protected CPS',
                 fontsize=13, fontweight='bold')
    ax.set_ylim([0, params.max_level + 0.4])
    ax.set_xlim([0, 200])
    ax.legend(loc='upper right', fontsize=10)
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('/Users/yash/Desktop/CPS ASSIGNMENTS/attack_timeline.png', dpi=150, bbox_inches='tight')
    print("Saved: attack_timeline.png")
    plt.show()

def main():
    """Main execution function"""
    
    print("\n" + "="*60)
    print(" ENHANCED CPS CYBERATTACK TOLERANCE SIMULATION")
    print("="*60)
    
    print("\nRunning enhanced simulation...")
    results, params, attack_start, attack_end = run_enhanced_simulation()
    
    print("Creating visualizations...\n")
    
    # Generate all plots
    create_comprehensive_plot(results, params, attack_start, attack_end)
    create_metrics_visualization(results, params, attack_start, attack_end)
    create_attack_timeline(results, params, attack_start, attack_end)
    
    print("\n" + "="*60)
    print(" SIMULATION COMPLETE")
    print("="*60)
    print("\nGenerated files:")
    print(" - comprehensive_comparison.png")
    print(" - metrics_comparison.png")
    print(" - attack_timeline.png")
    print("="*60)

if __name__ == "__main__":
    main()
