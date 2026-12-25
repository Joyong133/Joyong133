// Procedural ambience: everything is synthesised, nothing is sampled.
#pragma once
#include <atomic>
#include <cstdint>

struct AudioParams {  // targets 0..1, written by the world, smoothed in the synth
    std::atomic<float> master{0.7f}, wind{0}, rain{0}, birds{0}, crickets{0}, fire{0}, city{0}, space{0}, water{0}, room{0}, indoor{0}, pad{0}, washer{0};
    std::atomic<int> thunder{0}, boom{0}, click{0}, whoosh{0}, chime{0};
};
extern AudioParams gAudio;
void synth(float* out, int frames, float rate);  // interleaved stereo
bool audioStart();
void audioStop();
