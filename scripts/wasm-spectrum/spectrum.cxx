// The ky = 0 row of a 2D Fourier transform is the transform of the column
// sums. Using means just changes the normalization. Removing a conjugate pair
// on this row therefore subtracts the same real correction from every row.
#include <vtk_kissfft.h>
#include VTK_KISSFFT_HEADER(vtkkissfft_fft.h)
#include <algorithm>
#include <cmath>
#include <vector>

extern "C" double filterStripes(const unsigned char* original, int width, int height,
  int period, int notch, unsigned char* display, double* amplitudes)
{
  if (width < 2 || height < 1 || period <= 0 || notch < 0 || notch >= width / 2)
  {
    return -1;
  }
  std::vector<kiss_fft_cpx> means(width), spectrum(width), removed(width), correction(width);
  std::vector<double> noise(width);
  for (int x = 0; x < width; ++x)
  {
    noise[x] = 40 * std::cos(2 * std::acos(-1.0) * x / period);
    double sum = 0;
    for (int y = 0; y < height; ++y)
    {
      sum += original[y * width + x];
    }
    means[x].r = sum / height + noise[x];
  }
  auto forward = kiss_fft_alloc(width, 0, nullptr, nullptr);
  kiss_fft(forward, means.data(), spectrum.data());
  kiss_fft_free(forward);
  for (int k = 0; k <= width / 2; ++k)
  {
    amplitudes[k] = std::hypot(spectrum[k].r, spectrum[k].i) / width;
  }
  if (notch)
  {
    removed[notch] = spectrum[notch];
    removed[width - notch] = spectrum[width - notch];
  }
  auto inverse = kiss_fft_alloc(width, 1, nullptr, nullptr);
  kiss_fft(inverse, removed.data(), correction.data());
  kiss_fft_free(inverse);
  double squaredError = 0;
  for (int x = 0; x < width; ++x)
  {
    const double error = noise[x] - correction[x].r / width;
    squaredError += error * error;
    for (int y = 0; y < height; ++y)
    {
      const int i = y * width + x;
      display[i] = std::clamp(std::lround(original[i] + error), 0L, 255L);
    }
  }
  return std::sqrt(squaredError / width);
}
