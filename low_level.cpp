#include <Eigen/Dense>
#include <cpr/cpr.h>
#include <nlohmann/json.hpp>

#include <algorithm>
#include <chrono>
#include <cmath>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Json = nlohmann::json;
using Clock = std::chrono::steady_clock;

class Task {
public:
    explicit Task(int size)
        : size_(positive(size)),
          a_(Eigen::MatrixXd::Random(size_, size_)),
          b_(Eigen::VectorXd::Random(size_)),
          x_(Eigen::VectorXd::Zero(size_)) {
        a_.diagonal().array() += size_;
    }

    explicit Task(const Json& data)
        : identifier_(data.at("identifier").get<int>()),
          size_(positive(data.at("size").get<int>())),
          a_(size_, size_),
          b_(read_vector(data.at("b"), size_)),
          x_(read_vector(data.at("x"), size_)),
          time_(data.at("time").get<double>()) {
        const auto& rows = data.at("a");
        if (!rows.is_array() || rows.size() != static_cast<size_t>(size_)) {
            throw std::invalid_argument("Invalid matrix height");
        }
        for (int row = 0; row < size_; ++row) {
            a_.row(row) = read_vector(rows.at(row), size_).transpose();
        }
    }

    double work(const std::string& method) {
        const auto start = Clock::now();

        if (method == "lu") {
            x_ = a_.partialPivLu().solve(b_);
        } else if (method == "qr") {
            x_ = a_.colPivHouseholderQr().solve(b_);
        } else {
            throw std::invalid_argument("Expected lu or qr");
        }

        time_ = std::chrono::duration<double>(Clock::now() - start).count();
        const double residual = (a_ * x_ - b_).norm() / std::max(1.0, b_.norm());
        if (!std::isfinite(residual) || residual > 1e-8) {
            throw std::runtime_error("Invalid solution residual");
        }
        return residual;
    }

    double seconds() const { return time_; }

    Json to_json() const {
        Json rows = Json::array();
        for (int row = 0; row < size_; ++row) {
            Json values = Json::array();
            for (int col = 0; col < size_; ++col) {
                values.push_back(a_(row, col));
            }
            rows.push_back(values);
        }

        return {
            {"identifier", identifier_},
            {"size", size_},
            {"a", rows},
            {"b", write_vector(b_)},
            {"x", write_vector(x_)},
            {"time", time_},
        };
    }

private:
    static int positive(int value) {
        if (value <= 0) {
            throw std::invalid_argument("Expected a positive integer");
        }
        return value;
    }

    static Eigen::VectorXd read_vector(const Json& values, int size) {
        if (!values.is_array() || values.size() != static_cast<size_t>(size)) {
            throw std::invalid_argument("Invalid vector length");
        }
        Eigen::VectorXd result(size);
        for (int i = 0; i < size; ++i) {
            result(i) = values.at(i).get<double>();
        }
        return result;
    }

    static Json write_vector(const Eigen::VectorXd& values) {
        return std::vector<double>(values.data(), values.data() + values.size());
    }

    int identifier_ = 0;
    int size_;
    Eigen::MatrixXd a_;
    Eigen::VectorXd b_;
    Eigen::VectorXd x_;
    double time_ = 0.0;
};

void run_worker(int count) {
    if (count <= 0) {
        throw std::invalid_argument("Task count must be positive");
    }

    const cpr::Url url{"http://127.0.0.1:8000/"};
    for (int completed = 0; completed < count;) {
        const auto response = cpr::Get(url, cpr::Timeout{5000});
        if (response.status_code == 204) {
            continue;
        }
        if (response.status_code != 200) {
            throw std::runtime_error("GET failed: " + std::to_string(response.status_code));
        }

        Task task(Json::parse(response.text));
        const double residual = task.work("lu");
        const auto posted = cpr::Post(
            url,
            cpr::Header{{"Content-Type", "application/json"}},
            cpr::Body{task.to_json().dump()},
            cpr::Timeout{30000}
        );
        if (posted.status_code != 204) {
            throw std::runtime_error("POST failed: " + std::to_string(posted.status_code));
        }
        ++completed;
        std::cout << "Task " << completed << ": " << task.seconds()
                  << " s, residual=" << residual << '\n';
    }
}

void benchmark() {
    std::cout << "size,method,threads,median_seconds,max_residual\n";

    for (const int size : {128, 512, 1024, 2048}) {
        Task task(size);
        for (const std::string method : {"lu", "qr"}) {
            for (const int threads : {1, 2, 4}) {
                Eigen::setNbThreads(threads);
                task.work(method);  // Warm-up
                std::vector<double> times;
                double max_residual = 0.0;
                for (int trial = 0; trial < 5; ++trial) {
                    max_residual = std::max(max_residual, task.work(method));
                    times.push_back(task.seconds());
                }
                std::sort(times.begin(), times.end());
                std::cout << size << ',' << method << ',' << Eigen::nbThreads()
                          << ',' << times[times.size() / 2] << ',' << max_residual << '\n';
            }
        }
    }
}

int main(int argc, char** argv) {
    try {
        if (argc == 2 && std::string(argv[1]) == "--benchmark") {
            benchmark();
        } else if (argc == 1) {
            run_worker(10);
        } else if (argc == 2) {
            run_worker(std::stoi(argv[1]));
        } else {
            throw std::invalid_argument("Usage: low_level [task_count | --benchmark]");
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
