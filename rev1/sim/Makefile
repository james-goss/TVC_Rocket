CXX = g++
CXXFLAGS = -std=c++17 -O3 -Icommon -Iflight_software -Isim

SOURCES = $(wildcard common/*.cpp) $(wildcard flight_software/*.cpp) $(wildcard sim/*.cpp)
HEADERS = $(wildcard common/*.h) $(wildcard flight_software/*.h) $(wildcard sim/*.h)

tvc_sim: $(SOURCES) $(HEADERS)
	$(CXX) $(CXXFLAGS) $(SOURCES) -o tvc_sim

clean:
	rm -f tvc_sim
