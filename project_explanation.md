# egg_tracker

## Description
*egg_tracker* is a cognitive monitoring system designed to enhance the learning experience. It uses EEG devices to analyze brain activity in real time,
 allowing to measure the attention, effort level and stress of students while performing tests or assignments. Through this technology, the system dynamically
  adjusts the difficulty of questions based on the brain's of questions based on brain activity, keeping students in the “sweet spot” of their cognitive ability, 
  which optimizes their performance  and maintains their motivation. This approach is based on the concept of *flow*, where students feel challenged, but not overwhelmed.


## Project Structure

### Backend
The backend is responsible for the core logic, data processing and communication with the test hardware and software.

#### src/api/

### `dependencies.py`

This API dependency module manages dependency injection for various parts of the system, including database connection, EEG device management and EEG signal processing.

#### Main Dependencies

 **`get_db`**:
   - Establishes the connection to the database asynchronously.
   - Ensures that the connection is handled correctly and is closed at the end of the operation.
   - Parameter**: Receives the database configuration from the configuration file.
   - Result**: Returns a database connection (`AsyncDatabase`) that will be used in other parts of the backend to interact with user data and sessions.

 **`get_device_manager`**:
   - Provides the instance of a device manager, which manages the connection to the EEG device.
   - **Parameter**: Receives the system configuration (which includes device settings).
   - Result**: Returns an instance of `DeviceManager`, in charge of connecting and managing the EEG device.

 **`get_eeg_processor`**:
   - Provides an instance of an EEG signal processor.
   - Parameter**: Receives the system configuration, which includes the parameters for processing EEG signals.
   - Result**: Returns an instance of `EEGProcessor`, which will be responsible for processing the EEG device signals and analyzing the brain activity.

 **`get_current_user`**:
   - Gets the authenticated user from a JWT token.
   - Uses the token provided by the client to retrieve the user data from the database.
   - Parameters**: Receives the authentication token (`token`) and the database connection (`db`).
   - Result**: Returns the authenticated user's `User` object.
   - Exception**: Throws an `HTTPException` if the token is invalid or the user is not found in the database.

 **`get_current_active_user`**:
   - Checks if the current user is active before allowing access to system functionalities.
   - Parameter**: Receives the `User` object from the `get_current_user` function.
   - Result**: Returns the `User` object if the user is active.
   - Exception**: Throws an `HTTPException` if the user is inactive.

### `main.py`

This module contains the main configuration of the FastAPI application, including API configuration, routers, exception handlers and the health checkpoint.

#### Main Functions

 **`create_application`**:
   - Creates and configures the main instance of the FastAPI application.
   - Configures the routes, middleware and exceptions for the API.
   - Result**: Returns a fully configured `FastAPI` instance.

 **`_register_routers`**:
   - Registers the API routers, which define the endpoints for interacting with the system.
   - Includes routers for **devices**, **users** and **sessions**.
   - **Result**: Adds the endpoints to the application to access resources related to devices, users and sessions.

 **`_register_exception_handlers`**:
   - Registers custom handlers for specific exceptions.
   - In this case, the `EEGLearningError` exception is handled to customize the error response when this exception is thrown.
   - Result**: Adds an exception handler to return a detailed response when an `EEGLearningError` occurs.

 **`_register_health_check`**:
   - Registers a health endpoint that allows to check the API status.
   - Result**: Adds a `/api/health` endpoint that returns the API status, version and environment.

#### Routing Register

- Devices (`/api/v1/device`)**: Contains paths related to EEG device management and control.
- Users (`/api/v1/users`)**: Contains paths to manage users, authentication and personal data.
- Sessions (`/api/v1/sessions`)**: Contains paths to manage EEG-based learning sessions.

#### CORS configuration

The application is configured with CORS middleware to allow requests from different sources, which is useful when the API is consumed from a frontend in another domain.

#### Exception Handling

A custom exception handler has been added for the `EEGLearningError` exception, which can be thrown in specific situations related to EEG-based learning. 
When this exception is caught, the response includes details such as the type of error, the message and an additional error code.

#### Health Check

The API includes a health endpoint that returns a “healthy” status, along with the version of the application and the environment in which it is running. This is useful for
 monitoring and verifying the health of the system.


### `models.py`

This module defines the data models used for the validation and structuring of the information handled in the API. It uses Pydantic to guarantee that the data entering and leaving the 
and exit the application are correctly validated.

#### Main Models

 **`StudentCreate`**:
   - Represents the data required to create a new student in the system.
   
   - **Fields**:
     - `name`: The name of the student (text string).
     - age`: The age of the student (integer).
     - grade_level`: The grade level the student is in (integer).

   - **Extra Configuration**: 
     - Include a usage example in the configuration to facilitate understanding of the expected structure.

   - **Example**:
     ```json
     {
       "name": "John Doe",
       "age": 15,
       "grade_level": 10
     }
     ```
     ```

 **`DeviceStatus`**:
   - Represents the status of the connected EEG device.
   - **Fields**:
     - `connected`: Indicates whether the device is connected (boolean).
     - `device_info`: Additional information about the device, such as model or manufacturer (optional string dictionary).
     - `signal_quality`: EEG signal quality, represented as a dictionary of signals and their values (optional dictionary with `str` type keys and `float` type values).

 **`CognitiveStateResponse`**:
   - Represents the response obtained by analyzing the cognitive state of the learner at a given time.
   - **Fields**:
     - `timestamp`: Timestamp of the response (date and time).
     - `cognitive_state`: Dictionary that maps aspects of cognitive state to numerical values, such as attention, effort, etc. (dictionary from `str` to `float`).
     - `difficulty_adjustment`: Adjustment in question difficulty based on cognitive state (float value).

 **`TestSessionResponse`**:
   - Represents a student's test session in the system, including tracking of questions and performance.
   - **`Fields`**:
     - `id`: Unique ID of the test session (text string).
     - student_id`: ID of the student taking the test (text string).
     - start_time`: Start time of the test session (date and time).
     - end_time`: End time of the test session (optional date and time).
     - `questions_asked`: List of questions asked to the student during the session (list of text strings).
     - `cognitive_states`: List of cognitive states recorded during the session (list of dictionaries from `str` to `float`).
     - `final_score`: Final score of the test session (optional float).

   - **Extra Configuration**:
     - `orm_mode = True` is set to make the model compatible with database object mapping in an ORM (Object-Relational Mapper).


#### src/core/

### `brainwave_analyzer.py`

This module contains the `BrainwaveAnalyzer` class, which is responsible for analyzing brainwave patterns from EEG readings. It uses 
a signal processor to calculate the power of different types of brainwaves.

#### Classes and Main Functions

 **`BrainwaveAnalyzer`**:
   - This class is responsible for analyzing EEG readings and extracting relevant brainwave features.
   
   **Methods**:

   - **`__init__`**:
     - Initializes the class with a `SignalProcessor` object that will be used to process EEG signals.
     - **Arguments**:
       - `sampling_rate`: Sampling frequency of EEG readings (default 250 Hz).
     
   - **`analyze_brainwaves`**:
     - Analyzes the brainwave patterns in the provided readings and returns a dictionary with the relative power of each brainwave type.
     - **arguments**:
       - `readings`: List of `EEGReading` objects containing the EEG readings data.
       - `channels`: Optional list of specific channels to be analyzed. If not provided, all channels of the first reading are analyzed.
     - **Return**: A dictionary that maps each brainwave type (e.g., alpha, beta, delta) to its relative power calculated from the readings.
     
   **Process**:
   - For each brainwave type in `BrainwaveType`, the power of that wave in each of the specified channels is calculated.
   - It uses the `SignalProcessor` object to calculate the power in the corresponding frequency bands.
   - Averages the power of each brainwave across all specified channels.

#### Dependencies

- **`SignalProcessor`**: Used to calculate brainwave power in the corresponding frequency bands.
- **`BrainwaveType` and `EEGReading`**: Data models that define brainwave types and EEG readings respectively.

This analysis is crucial for the attention and cognitive challenge assessment system in the context of EEG-based adaptive testing.


### `cognitive_analyzer.py`

This module contains the `CognitiveAnalyzer` class, which performs advanced cognitive state analysis using EEG readings. It calculates detailed cognitive
 metrics and basic cognitive state from features extracted from brain signals.

#### Classes and Main Functions

 **`CognitiveAnalyzer`**:
   - Class responsible for analyzing the cognitive state of an individual using EEG data. It provides both basic and detailed analysis of various cognitive metrics.

   **Methods**:

   - **`__init__`**:
     - Initializes the class with parameters such as sampling rate, window size and baseline duration.
      Uses a `SignalProcessor` to process the EEG signals and a `StandardScaler` to normalize the features.
     - **Arguments`:
       - `sampling_rate`: Sampling rate of EEG readings (default 250 Hz).
       - window_size`: Window size for analysis (default 1000).
       - baseline_duration`: Duration of the baseline for the analysis (default 2000).
     
   - **`analyze_cognitive_state`**:
     - Performs a comprehensive analysis of cognitive state from EEG readings, returning both baseline cognitive state and detailed metrics if needed.
     - **Arguments**:
       - `readings`: List of `EEGReading` objects containing EEG readings.
       - `return_detailed`: Boolean indicating whether detailed metrics should be returned.
     - return**: A tuple with the basic cognitive state (`CognitiveState`) and detailed metrics (`CognitiveMetrics`), if requested.
     
   - **`_extract_features`**:
     - Extracts relevant features from EEG readings, including frequency band strengths, inter-channel coherence, and complexity measures.
   
   - **`_calculate_cognitive_state`**:
     - Calculates basic metrics of cognitive state, such as attention, engagement, cognitive load, and fatigue.
   
   - **`_calculate_detailed_metrics`**:
     - Calculates detailed cognitive metrics, including focus stability, stress level, relaxation level, flow state probability, and engagement quality.

   - **`_calculate_entropy`**:
     - Calculates the Shannon entropy of the EEG signal, providing a measure of signal unpredictability.
   
   - **`_calculate_complexity`**:
     - Calculates the Lempel-Ziv complexity of the EEG signal, providing a measure of the diversity of patterns in the signal.
   
   - **`_safe_divide`**:
     - Performs safe division, returning a default value in case of error or division by zero.
     
 **`CognitiveMetrics`**:
   - A data structure (`dataclass`) containing the detailed cognitive metrics calculated in the analysis, such as attention score, focus stability, stress level, relaxation, among others.

#### Dependencies

- **`SignalProcessor`**: Used to calculate band strengths and inter-channel coherence in EEG signals.
- **`BrainwaveType` and `EEGReading`**: Data models representing brainwave types and EEG readings respectively.
- **`StandardScaler`**: Used to normalize features extracted from EEG signals.
- **`CognitiveState`**: A model representing basic cognitive metrics, such as attention, engagement and cognitive load.


### `cognitive_state.py`

This module defines the `CognitiveState` class, which represents the current cognitive state of a student. It includes key metrics 
such as attention, engagement, cognitive load and fatigue, which are fundamental to assess the level of cognitive performance in real time.

#### Classes and Main Functions

 **`CognitiveState`**:
   - Represents the cognitive state of a student at a given point in time. Includes four key metrics related to a student's mental and physical state.

   **Attributes**:
   - `attention`: Student's level of attention, based on EEG signals.
   - Engagement`: Level of student engagement with the task.
   - cognitive_load`: Cognitive load of the student, measuring the mental effort required.
   - `fatigue`: Mental fatigue level of the student, calculated from EEG signals.

   **Methods**:
   - **`to_dict`**:
     - Converts the `CognitiveState` object into a dictionary for easy use and storage.
     - **Return**: A dictionary with the cognitive metrics (`attention`, `engagement`, `cognitive_load`, `fatigue`).
   
   - **`from_dict`**:
     - Creates a `CognitiveState` object from a dictionary containing the cognitive metrics.

   - **`arguments`**:
     - `data`: A dictionary with keys such as `'attention'`, `'engagement'`, `'cognitive_load'` and `'fatigue'`, corresponding to the cognitive metrics.
     - A `CognitiveState` object with the values provided in the dictionary.


### `eeg_processor.py`

This module implements the `EEGProcessor` class, which is responsible for processing EEG data and determining the cognitive state of the student in real time. 
It uses a data buffer and a signal processor to compute various cognitive metrics that are essential to dynamically adjust the difficulty of the questions based on the student's mental state. 
the difficulty of the questions based on the student's mental state.

#### Classes and Main Functions

 **`EEGProcessor`**:
   - This class handles EEG data input, calibrates the system, updates cognitive state, and calculates difficulty settings based on brain activity.

   **Attributes**:
   - `window_size`: Window size for EEG data processing.
   - data_buffer`: Circular buffer that stores recent EEG readings.
   - cognitive_state`: Object of type `CognitiveState` that stores the cognitive state of the student.
   - baseline_values`: Calibration baseline values for EEG channels.
   - calibrated`: Indicates whether the system has been calibrated.
   - signal_processor`: Instance of the `SignalProcessor` class that is used to calculate the brain band powers.

   **Methods**:
   - **`process_reading`**:
     - Processes a new EEG reading and updates the cognitive state.
     - **Arguments**:
       - `reading`: A reading of type `EEGReading`.
     - **Return**: The updated cognitive state of type `CognitiveState`.
   
   - **`_calibrate`**:
     - Sets the baseline values of the EEG channels from the first readings.
     - This process is necessary to initialize the system and ensure accurate readings.
   
   - **`_update_cognitive_state`**:
     - Updates the cognitive state using the most recent data in the EEG buffer.
     - Calculates attention, engagement, cognitive load and fatigue metrics using brain band strengths (delta, theta, alpha, beta).
   
   - **`_safe_divide`**:
     - Performs safe division, avoiding errors when the denominator is 0. If the denominator is 0, returns a default value.
   
   - **`get_difficulty_adjustment`**:
     - Computes an adjustment to question difficulty based on cognitive state. Considers attention, cognitive load and fatigue to recommend an appropriate difficulty.
     - **Return**: An adjustment value between -1.0 and 1.0, indicating the recommended difficulty.


#### src/data/models/


### `base.py`

This file defines the custom base class for database models, which provides common fields and functionality for all database entities. 
It uses SQLAlchemy to handle table creation and update, and automates the generation of table names based on class names.

#### Classes and Main Functions

 **`CustomBase`**:
   - A custom base class for database models. It implements a number of common features that can be shared among all data models.

   **Attributes**:
   - **`__tablename__`**: A class method that automatically generates the table name from the lowercase class name. This ensures that the table name is consistent with the entity name.
   - **`id`**: A field that defines a primary key for each model. It is an auto-incremental integer.
   - **`created_at`**: A field that records the date and time of the record creation. It is automatically set at the time of creation.
   - **`updated_at`**: A field that is automatically updated with the current date and time whenever the record is modified.

   **Methods**:
   - **`__tablename__`**: Defines the table naming convention automatically, generating the table name from the class name.

 **`Base`**:
   - An instance of the `declarative_base` class, which is used to create the model classes. The `CustomBase` class is passed as argument, so that all models inherit the attributes 
   and methods defined in `CustomBase`.


### `session.py`

This file contains the database models related to the EEG sessions, including individual EEG readings and cognitive state measurements during the testing sessions. 
The models are designed to store information related to EEG recordings and measurements associated with students' cognitive activity during testing.

#### Main Classes and Functions

**`Session`**:
- Represents an EEG recording session.

**Attributes**:
- **`user_id`**: Foreign key referencing the user who performed the test.
- **`device_type`**: Type of device used to perform the EEG measurement.
- **`start_time`**: Start time of the session.
- **`end_time`**: End time of the session.
- **`metadata`**: Additional information about the session, stored in JSON format.

**Relationships**:
- **`user`**: Relationship with the `User` model, indicating the user who performed the session.
- **`readings`**: Relationship with the `EEGReading` model, containing the EEG readings performed during the session.
- **`cognitive_states`**: Relation to the `CognitiveState` model, containing cognitive state data during the session.

**`EEGReading`**:
- Represents an individual EEG reading recorded during a session.

**Attributes**:
- **`session_id`**: Foreign key referencing the session to which the reading belongs.
- **`timestamp`**: Timestamp of the reading.
- **`channel_data`**: EEG signal data stored in JSON format, representing channel measurements.
- **`signal_quality`**: Quality of the recorded signal.

**Relations**:
- **`session`**: Relation to the `Session` model, containing information about the session to which the reading belongs.

 **`CognitiveState`**:
- Represents cognitive state measurements during an EEG session.

**Attributes**:
- **`session_id`**: Foreign key referencing the session to which the data belongs.
- **`timestamp`**: Timestamp of the cognitive state record.
- **`attention`**: Attention level measurement.
- **`engagement`**: Engagement level measurement.
- **`cognitive_load`**: Cognitive load measurement.
- **`fatigue`**: Fatigue level measurement.

**Relationships**:
- **`session`**: Relationship to the `Session` model, containing information about the session in which the cognitive state measurements were recorded.

### `user.py`

This file contains database models related to users, including contact information, credentials, and device preferences.
Models allow you to manage both users' personal data and their device-specific settings.

#### Main Classes and Functions

**`User`**:
- Represents a user in the system.

**Attributes**:
- **`email`**: User email, must be unique and is used for identification.
- **`full_name`**: User full name.
- **`hashed_password`**: User password stored securely (encrypted).
- **`is_active`**: Indicates whether the user account is active (default is `True`).

**Relationships**:
- **`sessions`**: Relationship with the `Session` model, which stores the EEG sessions associated with this user.
- **`device_preferences`**: Relationship with the `DevicePreference` model, which stores the user's device preferences.

**`DevicePreference`**:
- Represents a user's device preferences.

**Attributes**:
- **`user_id`**: Foreign key referencing the user to whom the preferences belong.
- **`device_type`**: Device type preferred by the user.
- **`settings`**: Device settings stored in JSON format, allowing various device-specific settings to be saved.

**Relationships**:
- **`user`**: Relationship to the `User` model, containing information about the user whose preferences are being stored.

#### src/data/repositories/

### `base.py` 

This file implements the base repository pattern, providing common CRUD (Create, Read, Update, Delete) operations for all database models. The `BaseRepository` 
class is generic and can be used with any model that inherits from `Base`.

#### Main Classes and Functions

**`BaseRepository`**:
- Implements common CRUD operations for any model that inherits from `Base`.

**Attributes**:
- **`model`**: The SQLAlchemy model class on which the CRUD operations will be executed.
- **`session`**: The asynchronous database session (`AsyncSession`) used to interact with the database.

**Methods**:
- **`get(id: int) -> Optional[ModelType]`**: Gets a single record by its ID.
- **`get_all() -> List[ModelType]`**: Gets all records in the table associated with the model.
- **`create(**kwargs) -> ModelType`**: Creates a new record using the values ​​passed as parameters.
- **`update(id: int, **kwargs) -> Optional[ModelType]`**: Updates an existing record with new values ​​for the specified fields.
- **`delete(id: int) -> bool`**: Deletes a record by its ID, returning `True` if the deletion was successful, or `False` if the record was not found.


#### src/models/

### `cache.py` 

This file implements a Redis-based caching system designed to handle EEG data and cognitive states.
It uses the `redis.asyncio` library to perform asynchronous read and write operations on Redis.

#### Main Classes and Functions

**`RedisCache`**:
- Class responsible for interacting with Redis to store and retrieve EEG readings and cognitive states.

**Attributes**:
- **`settings`**: Settings required to connect to the Redis service, loaded from the configuration file.
- **`redis`**: Redis instance used to store cognitive states data.
- **`raw_redis`**: Redis instance used to store EEG reading data without additional processing.

**Methods**:
- **`store_reading(reading, ttl: int = 3600)`**: Stores an EEG reading in the Redis cache with a specified time-to-live (TTL). The reading is saved in `pickle` format.
- **`store_cognitive_state(cognitive_state, ttl: int = 3600)`**: Stores a cognitive state in the Redis cache, converting it to JSON format before saving.
- **`get_recent_readings(duration: timedelta = timedelta(minutes=5)) -> List[Dict]`**: Retrieves recent EEG readings stored in Redis, filtered by the time specified in `duration`.
- **`get_cognitive_state_history(duration: timedelta = timedelta(minutes=5)) -> List[Dict]`**: Retrieves the history of cognitive states stored in Redis, filtered by the time specified in `duration`.


### `data_store.py` 

This file contains the implementation of the `DataStore` class, which is responsible for persisting and retrieving data related to EEG readings, test sessions, 
and student progress. It uses SQLAlchemy to interact with the database asynchronously.
#### Main Classes and Functions

**`DataStore`**:
- Class responsible for managing data persistence and retrieving information from the database.

**Attributes**:
- **`engine`**: Asynchronous database engine created with SQLAlchemy.
- **`async_session`**: Asynchronous session factory to interact with the database.

**Methods**:
- **`initialize()`**: Initializes the database tables.
- **`store_eeg_reading(reading: EEGReading) -> None`**: Stores an EEG reading in the database.
- **`store_test_session(session: TestSession) -> None`**: Stores a test session along with its results.
- **`get_student_sessions(student_id: str, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> List[TestSession]`**: Retrieves a student's test sessions within a date range.
- **`get_student_progress(student_id: str) -> Dict[str, Any]`**: Calculates a student's progress, including the number of sessions completed, the average score, and the average difficulty of the sessions.


### `models.py` 

This file defines the data models used in the system, including EEG readings, student information, test questions, and test sessions. 
It uses classes and dataclasses to represent the different elements of the system in a structured manner.

#### Classes and Structures

**`BrainwaveType`**:
- Enum that defines the different types of brain waves and their frequency ranges.

**Wave Types**:
- **`DELTA`**: Low frequency waves (0.5 - 4 Hz) associated with deep sleep.
- **`THETA`**: Intermediate frequency waves (4 - 8 Hz) associated with drowsiness or meditation.
- **`ALPHA`**: Moderate frequency waves (8 - 13 Hz) associated with relaxed consciousness.
- **`BETA`**: Higher frequency waves (13 - 30 Hz) associated with active thinking.
- **`GAMMA`**: High frequency waves (30 - 100 Hz) associated with high-level cognitive processes.

**`EEGReading`**:
- Class that represents a single EEG reading, including a time stamp and channel data.

**Attributes**:
- **`id`**: Unique reading identifier (UUID).
- **`timestamp`**: Timestamp of the reading.
- **`channels`**: EEG channel data.
- **`quality`**: Signal quality, optional.

**`Student`**:
- Class that stores information about a student and their learning profile.

**Attributes**:
- **`id`**: Unique student identifier (UUID).
- **`name`**: Name of the student.
- **`age`**: Age of the student.
- **`grade_level`**: Grade level of the student.
- **`baseline_metrics`**: Optional baseline metrics for the student, such as previous scores or cognitive characteristics.

 **`TestQuestion`**:
- Class representing a test question, including content, difficulty level, and answer options.

**Attributes**:
- **`id`**: Unique identifier for the question (UUID).
- **`content`**: The content or text of the question.
- **`difficulty`**: Difficulty level of the question (from 0.0 to 1.0).
- **`subject`**: Subject or knowledge area of ​​the question.
- **`topic`**: Specific topic of the question.
- **`correct_answer`**: Correct answer to the question.
- **`options`**: List of answer options.

**`TestSession`**:
- Class recording a student's test session, including questions asked, cognitive states, and final score.

**Attributes**:
- **`id`**: Unique identifier for the session (UUID).
- **`student_id`**: Student ID associated with the session.
- **`start_time`**: Start time of the session.
- **`end_time`**: End time of the session (optional).
- **`questions_asked`**: List of IDs of the questions asked during the session.
- **`cognitive_states`**: List of cognitive states recorded during the session.
- **`final_score`**: Final score of the session (optional).


#### src/device/


### `device_interface.py` 

This file contains the interface and implementation of an EEG device, using an abstract base class for connection, data transmission, and signal quality management. 
It also includes a mock device implementation for testing and development.

#### Classes and Functions

**`DeviceInterface`**:
- **Description**: Abstract base class for the EEG device interface. Defines the methods needed to interact with a real or simulated EEG device.

**Methods**:
- **`connect`**: Establishes the connection with the device. Returns a boolean value indicating whether the connection was successful.
- **`disconnect`**: Disconnects from the device.
- **`stream`**: Asynchronous method that allows obtaining EEG readings from the device in the form of an asynchronous iterator (`AsyncIterator`).
- **`get_device_info`**: Obtains information about the device, such as name, model, serial number, etc.
- **`check_signal_quality`**: Checks the signal quality for each channel of the device, returning a dictionary with the signal quality for each one.

**`MockEEGDevice`**:
- **Description**: Implementation of a mock device for testing and development. Simulates the behavior of a real EEG device without requiring hardware.

**Attributes**:
- **`sampling_rate`**: Sampling rate in Hz to generate the EEG readings (default 250 Hz).
- **`connected`**: Connection status of the device (initially `False`).
- **`channels`**: List of simulated channels on the EEG device (e.g. `'Fz'`, `'Cz'`, `'Pz'`).

**Methods**:
- **`connect`**: Simulates connection to the device, setting the `connected` state to `True`.
- **`disconnect`**: Simulates disconnection from the device, changing the `connected` state to `False`.
- **`stream`**: Generates mock EEG readings using random time-based data, simulating each channel's signal and quality. It uses an asynchronous generator that outputs EEG readings every so often (depending on the sampling rate).
- **`get_device_info`**: Returns mock device information, such as model name, serial number, and firmware version.
- **`check_signal_quality`**: Returns a mock signal quality value for each channel, in this case a constant value of 0.95 for all channels.



### `device_manager.py`

This file contains the `DeviceManager` class, which manages connections and interfaces for EEG devices, allowing to connect and disconnect devices, and provide access to their interface.

#### Classes and Functions

**`DeviceManager`**:
- **Description**: Class that manages EEG device connections and allows to interact with different types of devices (real or simulated). It is responsible for managing the active device and connecting/disconnecting these devices.

**Attributes**:
- **`available_devices`**: Dictionary that maps the device type to its corresponding class (in this case, `'mock'` maps to `MockEEGDevice`). This allows to add more device types in the future.
- **`active_device`**: Active connected device, of type `DeviceInterface`. Initially, this value is `None` until a device is connected.

**Methods**:
- **`connect_device`**:
- **Description**: Connects to a specific EEG device, using the device type as an argument.
- **Parameters**:
- `device_type` (str): The type of device to connect to (e.g. `'mock'` for a simulated device).
- `**kwargs`: Additional parameters specific to the device connection (such as sampling rate, etc.).
- **Returns**: The connected device of type `DeviceInterface`.
- **Details**: If there is already an active device, first disconnect it before connecting the new device. If the connection fails, the error is handled and an exception is raised.

- **`disconnect_device`**:
- **Description**: Disconnects the currently connected active device.
- **Details**: If there is no active device, do nothing. If the device is connected, try to disconnect it and handle any errors.


#### src/utils/

### `exceptions.py` 

This file contains the custom exception definitions for the EEG-based learning system. Exceptions are designed to provide specific and detailed error handling at different stages of the EEG data acquisition, processing, and storage process, as well as during test administration.

#### Exception Classes

**`EEGLearningError`**:
- **Description**: Base exception for all errors related to the EEG learning system. Any exception derived from this class will be handled in the context of the EEG system.

**`DeviceError`**:
- **Description**: Exception that is raised when there is a problem with the EEG device. This could include connection errors, disconnection errors, or malfunctioning hardware of the device.

**`ProcessingError`**:
- **Description**: Exception that is raised when there is an error during processing of EEG data. This could be caused by problems analyzing the EEG signals or trying to interpret the data.

**`StorageError`**:
- **Description**: Exception that is raised when there is a problem with data storage. This may include failures to save or retrieve data from the database or caching system.

**`CalibrationError`**:
- **Description**: Exception that is raised when an error occurs during system calibration. Calibration may involve configuring the device or adapting the system to the characteristics of a new user or environment.

**`TestingError`**:
- **Description**: Exception that is raised when there is a problem during test administration. This may include errors in executing questions, recording student responses, or collecting assessment-related data.



### `logging_config.py`

This file manages the configuration and formatting of system logs, providing a flexible way to log messages to both the console and log files. It supports output of structured logs in JSON format and the ability to handle rotating logs.

#### Components

**`CustomFormatter`**:
- **Description**: A custom log formatter that adds support for colors in the console and structured output.
- **Log Level Colors**: The formatter uses different colors to represent different log levels (e.g. cyan for `DEBUG`, red for `ERROR`).
- **JSON Format**: If the JSON option is enabled, logs are structured as JSON objects that include details such as timestamp, level, logger name, message, module, function, and line.

**`setup_logging`**:
- **Description**: Configures the logging system with handlers for the console and files.
- **Arguments**:
- `log_dir` (optional): Directory where log files will be stored.
- `level`: The logging level (e.g. `INFO`, `DEBUG`, `ERROR`).
- `enable_json`: Enable or disable JSON structured format for logs.
- **Features**:
- **Console Handler**: Logs messages to the console in the specified format. Can include color and JSON output.
- **Rotating File Handlers**: If a log directory is provided, logs will be saved to rotating files to prevent indefinite growth. Regular logs are stored in `eeg_learning.log`, while errors are saved in `errors.log`.

**`get_logger`**:
- **Description**: Gets a logger with the specified name. Uses global logger settings, allowing different modules in the project to use the same logging system with specific names.



### `signal_processing.py`

This file contains the `SignalProcessor` class, which implements an advanced set of methods for EEG signal processing. It includes techniques for artifact removal, feature extraction, and filter application.

#### Components

**`SignalProcessingConfig`**:
- **Description**: A configuration class that defines key parameters for EEG signal processing, such as sampling rate, artifact threshold, and parameters for wavelet decomposition.
- **Key Attributes**:
- `sampling_rate`: Sampling rate (default 250 Hz).
- `notch_freq`: Baseline frequency for the notch filter (default 50 Hz).
- `filter_order`: Filter order used in the high- and low-pass filters.
- `wavelet_name`: Name of the wavelet used for decomposition (default 'db4').
- `artifact_threshold`: Z-score threshold for artifact removal.
- `baseline_correction`: Indicates whether baseline correction should be applied.
- `ica_components`: Number of components to apply ICA to.

 **`SignalProcessor`**:
- **Description**: The main class that implements EEG signal processing. It includes methods to preprocess the signal, remove artifacts, apply ICA, and extract features.

- **Main Methods**:
- **`_initialize_filters`**: Initializes the filters needed for signal processing, including a notch filter for mains interference, a high-pass filter to remove DC offset, and a low-pass filter to prevent aliasing.
- **`preprocess_signal`**: Main method for signal preprocessing. Applies the filters, removes artifacts, and if necessary, applies ICA for artifact removal.
- **`remove_artifacts`**: Removes artifacts from the signal using the Z-score approach, interpolating missing values ​​when artifacts are detected.
- **`apply_ica`**: Applies ICA (Independent Component Analysis) to separate and remove signal artifacts such as eye movements or muscle artifacts.
- **`_identify_artifact_components`**: Identifies components that correspond to artifacts based on properties such as kurtosis and high frequency.
- **`extract_features`**: Extracts a complete set of features from the EEG signal, including time domain, frequency domain, wavelet, and complexity measures.
- **`_extract_time_domain_features`**: Extracts time domain features such as mean, standard deviation, skewness, kurtosis, and mobility.
- **`_extract_frequency_domain_features`**: Extracts frequency domain features using the power spectrum of the signal.
- **`_extract_wavelet_features`**: Extracts wavelet-based features from the EEG signal.
- **`_calculate_mobility`**: Calculates mobility based on the Hjorth parameter, which describes the variability of the signal.
- **`_calculate_complexity`**: Calculates signal complexity using the Hjorth parameter, which describes the dynamic complexity of the signal.


### Tests


### `adaptive_test.py` 
This file contains the `AdaptiveTest` class, which handles adaptive testing based on the student's cognitive state and performance. It adjusts question difficulty in real time based on the student's cognitive load and engagement, as well as their performance on previous questions.

#### Components

**`AdaptiveTest`**:
- **Description**: The main class that manages an adaptive testing session for a student, adjusting question difficulty based on their cognitive state and performance.

- **Key Attributes**:
- `student`: The student who is taking the test.
- `question_bank`: Question bank that provides questions based on difficulty level.
- `current_difficulty`: The current difficulty of the question, adjusted dynamically.
- `session`: The current testing session including tracking of questions asked and cognitive states recorded.
- `current_question`: The current question being asked to the student.
- `consecutive_correct`: Number of consecutive correct answers.
- `consecutive_incorrect`: Number of consecutive incorrect answers.

**Main Methods**:
- **`get_next_question`**: Asynchronous method that determines the next question based on the student's current cognitive state and subject area. Adjusts difficulty based on cognitive state and past performance.
- **`submit_answer`**: Method to submit the student's answer to the current question. Evaluates whether the answer is correct and updates consecutive answer statistics.
- **`_adjust_difficulty`**: Adjusts the difficulty of questions based on cognitive load, student engagement, and past performance. Adjustment is made in a range of 0.1 to 0.9.
- **`end_session`**: Ends the test session and returns the session results.



### `question_bank.py` 

This file contains the `QuestionBank` class, which manages the question bank available for adaptive testing. It organizes questions by subject and difficulty, and provides methods for loading questions from a JSON file and selecting questions by difficulty level and subject area.

#### Components

**`QuestionBank`**:
- **Description**: The main class that manages the question bank, including loading from a JSON file, storing and organizing questions by subject and difficulty.

- **Key Attributes**:
- `questions`: Dictionary that stores all questions by their ID.
- `questions_by_subject`: Dictionary that organizes questions by subject and difficulty.

**Main Methods**:
- **`__init__`**: Constructor that initializes the question bank and, if a file path is provided, loads questions from a JSON file.
- **`load_questions`**: Loads questions from a JSON file and adds them to the bank. Each question becomes a `TestQuestion` object and is organized by subject and difficulty.
- **`add_question`**: Adds a new question to the bank, also organizing it by subject and difficulty.
- **`get_question`**: Returns a random question from a specific subject and difficulty, allowing for tolerance in difficulty. If no suitable question is found, `None` is returned.


### requirements.txt

### `requirements.txt`

This file contains all the dependencies required to run the project backend, organized by category. The dependencies are listed below, grouped by their purpose.

#### Project Dependencies

**Main Dependencies**:
- `numpy==1.26.2`: Library for numerical calculations.
- `scipy==1.11.4`: Library for scientific computing.
- `pandas==2.1.3`: Library for data manipulation and analysis.
- `scikit-learn==1.3.2`: Library for machine learning.
- `mne==1.5.1`: Library for processing and analyzing EEG data.
- `PyWavelets==1.5.0`: Library for wavelet transforms.

**Web Framework**:
- `fastapi==0.104.1`: High-performance web framework for APIs.
- `uvicorn[standard]==0.24.0`: ASGI server to run FastAPI.
- `python-multipart==0.0.6`: Library to handle multipart forms.
- `python-jose[cryptography]==3.3.0`: Library to manipulate JWTs (JSON Web Tokens).
- `passlib[bcrypt]==1.7.4`: Library to handle passwords securely.

**Database and Cache**:
- `sqlalchemy[asyncio]==2.0.23`: ORM for databases with asynchronous support.
- `alembic==1.12.1`: Database migration tool for SQLAlchemy.
- `asyncpg==0.29.0`: Asynchronous PostgreSQL driver.
- `redis[hiredis]==5.0.1`: Redis client with asynchronous support.

**Configuration and Validation**:
- `python-dotenv==1.0.0`: Library to load environment variables from a `.env` file.
- `pydantic[email]==2.5.2`: Library for data and configuration validation.
- `pydantic-settings==2.1.0`: Pydantic extension to handle configurations.

**Networking**:
- `aiohttp==3.9.1`: Library for asynchronous HTTP programming.
- `websockets==12.0`: Library for asynchronous WebSockets.

**Visualization and Graphics**:
- `matplotlib==3.8.2`: Library to create static graphics.
- `seaborn==0.13.0`: Library for statistical visualization.
- `plotly==5.18.0`: Library for interactive graphics.

**Machine Learning**:
- `torch==2.5.1`: Framework for scientific computing and neural networks.
- `pytorch-lightning==2.1.2`: Library to make working with PyTorch easier.

**Monitoring and Logging**:
- `prometheus-client==0.19.0`: Client for Prometheus, for monitoring metrics.
- `structlog==23.2.0`: Library to structure log records.

**Development Dependencies**:
- `pytest==7.4.3`: Testing framework.
- `pytest-asyncio==0.21.1`: Extension for asynchronous testing with `pytest`.
- `pytest-cov==4.1.0`: Tool to measure test coverage.
- `black==23.11.0`: Code formatter.
- `isort==5.12.0`: Tool to sort code imports.
- `mypy==1.7.1`: Static type checker for Python.


### docker/backend/

### `Dockerfile`

This file `Dockerfile` is located in the `docker/backend/` directory and defines the environment for running the backend of the project. It sets up the container with the necessary dependencies and configurations to execute the FastAPI application and run the project efficiently.

### Key Components:

 **Base Image**:
 - We use `python:3.12-slim` as the base image for the container. It is a minimal version of the Python image, ensuring the container remains lightweight and optimized.

 **Working Directory**:
 - The working directory is set to `/app`. All subsequent commands and operations are executed relative to this directory inside the container.

 **Environment Variables**:
 - `PYTHONDONTWRITEBYTECODE=1`: This environment variable ensures that Python does not generate `.pyc` files, optimizing the space used in the container.
 - `PYTHONUNBUFFERED=1`: This ensures that Python outputs logs in real time without buffering, which is useful for debugging and monitoring logs.

 **Installing System Dependencies**:
 - The command `apt-get update` followed by `apt-get install` installs system dependencies like `build-essential`, `curl`, and `libpq-dev`:
 - `build-essential` is used to compile Python packages that need compilation.
 - `libpq-dev` is the PostgreSQL client library, required to interact with PostgreSQL databases.
 - The `rm -rf /var/lib/apt/lists/*` command cleans up unnecessary files to reduce the image size.

 **Installing Python Dependencies**:
 - The `requirements.txt` file is copied into the container and used to install all the necessary Python dependencies with `pip install`. The `--no-cache-dir` option ensures that no cache is stored, further optimizing the image size.

 **Copying Project Files**:
 - The project files are copied into the container:
 - `backend/src` contains the source code for the backend.
 - `backend/tests` contains the test files for the backend.

 **Running Tests**:
 - As part of the image build process, the command `python -m pytest` is executed to run all tests. This helps ensure that the backend is working as expected during the build process.

 **Exposing Port**:
 - Port 8000 is exposed for communication with the outside world. This is where the FastAPI application will be accessible once the container is running.

 **Starting the Application**:
 - The container will run the FastAPI application with the `uvicorn` server. The command `CMD ["uvicorn", "src.eeg_learning.api.main:app", "--host", "0.0.0.0", "--port", "8000"]` starts the application, making it accessible via the host `0.0.0.0` and port `8000`.


### docker/frontend/

### `Dockerfile`  

The `Dockerfile` located in `docker/frontend/` defines the container environment for building and serving the frontend of the application. It follows a multi-stage build approach to optimize the image size and ensure that only the necessary files are included in the production image.

### Key Components:

#### Build Stage

 **Base Image**:
   - We use `node:20-alpine` as the base image for the build stage. Alpine is a minimal Linux distribution, which helps keep the image lightweight while providing the necessary environment to build the frontend application with Node.js.

 **Working Directory**:
   - The working directory is set to `/app`, where all subsequent operations will be executed.

 **Copying Package Files**:
   - The `package.json` and `package-lock.json` files are copied into the container. These files define the dependencies for the frontend application.

 **Installing Dependencies**:
   - The command `npm ci` is used to install the exact dependencies specified in the `package-lock.json` file. This is more reliable than `npm install` and ensures a consistent build across different environments.

 **Copying Project Files**:
   - The rest of the project files are copied into the container. This includes all the source code, assets, and configurations necessary for building the application.

 **Building the Application**:
   - The command `npm run build` is executed to build the frontend application. This will generate the optimized static files that can be served by a web server (e.g., Nginx).

#### Production Stage

 **Base Image for Production**:
   - The second stage uses `nginx:alpine` as the base image. Nginx is a fast and lightweight web server that will be used to serve the built frontend application.

 **Copying Built Assets**:
   - The built frontend assets from the build stage (`/app/dist`) are copied to the appropriate directory in the Nginx container (`/usr/share/nginx/html`). This is where Nginx looks for the static files to serve.

 **Copying Nginx Configuration**:
   - A custom `nginx.conf` file is copied to the container to configure Nginx. This file includes the necessary settings for serving the frontend application properly.

 **Exposing Port**:
    - Port 80 is exposed so that the frontend application can be accessed through the web server.

 **Starting Nginx**:
    - The command `CMD ["nginx", "-g", "daemon off;"]` is used to start the Nginx server in the foreground. This allows the container to keep running and serve the frontend application.



### examples

### `basic.usage.py`

# Basic Usage of the EEG Learning System

The `basic.usage.py` script demonstrates how to use the EEG Learning System. It connects to an EEG device, processes the EEG data to assess cognitive states, and tailors a test based on those states.
The script uses an adaptive testing approach to dynamically adjust the difficulty of questions, ensuring that the student remains in the optimal cognitive zone.

### Key Components:

**Logging Setup**:
- The script initializes logging using the `setup_logging` function to ensure that all activities are recorded for future analysis. Log entries are stored in the `logs` directory.

**Component Initialization**:
- `DeviceManager`: Manages the connection to the EEG device.
- `EEGProcessor`: Processes the EEG readings and derives the cognitive state of the student.
- `QuestionBank`: Provides the set of questions to be used in the adaptive test.
- `AdaptiveTest`: Manages the adaptive testing process, adjusting the difficulty of questions based on the cognitive state and performance of the student.

**Creating the Student Object**:
- A `Student` object is created to represent the test participant. The student's ID, name, age, and grade level are defined.

**Connecting to the EEG Device**:
- The `DeviceManager` is connected to a simulated EEG device (in this case, for demonstration purposes). In a real scenario, this would be replaced with connecting to a real EEG device.

**Adaptive Test**:
- The script initializes an instance of `AdaptiveTest`, which manages the difficulty of the adaptive test based on the cognitive states derived from the EEG readings.

**Processing EEG Readings**:
- The script enters an asynchronous loop where it continuously receives EEG readings from the device. The `EEGProcessor` processes these readings to determine the student's cognitive state.

**Test Adaptation**:
- For each EEG reading, the `AdaptiveTest` adjusts the test difficulty based on the current cognitive state and selects a question from the `QuestionBank`.
- The script records the question difficulty, content, and cognitive state.
- A simulated answer is chosen randomly, and the answer is sent to the `AdaptiveTest` to be evaluated for correctness.

**Stop After 10 Questions**:
- The loop ends after 10 questions have been asked to the student.

**End of Session**:
- After questions are completed, the session is ended and the results are logged.

### Exception Handling:
- The script is wrapped in a `try-except` block to catch any potential errors during the testing session. Any errors are logged with detailed information for easy debugging.

### EEG Device Flow Example:
- The EEG device transmits data asynchronously, and for each reading, the cognitive state is assessed. Based on this state, a question is selected, answered, and feedback is provided.

### Script Flow:
1. Initialize the recording and components.
2. Connect to the EEG device.
3. Begin adaptive testing, processing the EEG readings.
4. Ask questions, evaluate answers, and adjust difficulty.
5. Record the results and end the session after 10 questions.

### Requirements:
- This script assumes the presence of an EEG device and the environment required to run the system, including the dependencies defined in `requirements.txt`.


### `eeg_adaptive_test.py`


This script demonstrates an adaptive testing system using EEG data to dynamically adjust the difficulty of questions
 based on the cognitive state of the student. The script simulates the connection to an EEG device, processes EEG 
 readings, updates the cognitive state, and selects questions based on the cognitive state.

## Features

- **EEG Processing**: Uses EEG readings to calculate cognitive states like attention, engagement, cognitive load, and fatigue.
- **Adaptive Testing**: Dynamically adjusts the difficulty of questions based on the cognitive state.
- **Emulated Data**: Can simulate EEG data for testing purposes when no real EEG device is connected.
- **Logging**: Detailed logs of the process for debugging and monitoring the system's behavior.

## Workflow

1. **Initialize Components**:
   - The script sets up the necessary components such as the EEG Processor, Device Manager, Adaptive Test, and Question Bank.
   - The `Student` object is created to simulate a test session.

2. **Connect to Device**:
   - It connects to the EEG device (a mock device in this example).

3. **Process EEG Data**:
   - Simulates the streaming of EEG data and processes the readings to update the cognitive state.

4. **Dynamic Question Selection**:
   - Based on the current cognitive state, the script selects questions from the `QuestionBank`.
   - Questions are adapted in difficulty based on the student's cognitive state.

5. **Simulate Student Answer**:
   - After selecting a question, the script simulates a student's response and evaluates whether the answer is correct.

6. **End Session**:
   - The session ends after a predefined number of questions, and the results are logged.



### `real_time_monitoring.py`

# Real-Time EEG Monitoring

The `real_time_monitoring.py` script is responsible for performing real-time monitoring of EEG signals, processing the data to obtain the cognitive state of the user, and visualizing this data dynamically.
It uses spectral analysis techniques to obtain information about brain frequencies and provides interactive graphs to visualize the raw EEG data, spectral power, cognitive metrics, and brain activity map.

### Key Components:

**`RealTimeMonitor` class**:
- This class manages the real-time EEG monitoring flow. It handles caching of the data, spectral analysis, and real-time visualization.

**Visualization Configuration**:
- Several graphs are initialized to visualize:
- The raw EEG signals.
- The spectral power in different frequency bands.
- The cognitive metrics, such as alertness or concentration states.
- A map of brain activity based on spectral data.

**Monitoring Process**:
- **Connection to EEG Device**:
- The script connects to a simulated EEG device using `DeviceManager`. In a real case, a physical EEG device would be used.
- **Processing EEG Readings**:
- Each EEG reading is processed by the `EEGProcessor`, which obtains the cognitive state of the user from the brain signals.
- **Spectral Analysis**:
- Spectral analysis is performed to obtain the frequency components of the EEG signals. Using the `psd_welch` function of `MNE`, the power spectral density (PSD) is calculated and the powers in different frequency bands (alpha, beta, gamma, etc.) are extracted.

**Cache**:
- If enabled, EEG reading data and cognitive states are stored in a cache using Redis. This allows for efficient data storage and retrieval.

**Real-Time Update**:
- The script continuously updates the data buffers (EEG and cognitive states) and visualizations. The graphs are updated whenever new data is processed from the EEG device.

**Data Analysis and Visualization**:
- **Raw EEG**: The EEG signals are displayed as they are received from the device.
- **Spectral Power**: A graph with the spectral powers of the EEG signals is displayed.
- **Cognitive Metrics**: Cognitive states, such as alertness or concentration level, are displayed in a metrics graph.
- **Brain Map**: A brain activity map based on the spectral data is presented, allowing to observe how brain activity is distributed across different areas of the brain.

 **Flujo Asincrónico**:
   - El script usa `asyncio` para gestionar la lectura asincrónica de datos EEG y la actualización en tiempo real de las visualizaciones.

### Workflow:

1. **Initialization**:
- The script starts by setting up the recording and visualizations.
- The connection to the EEG device is established and monitoring is started.

2. **Processing Readings**:
- As EEG readings are received, the script processes them, extracts the cognitive state, and analyzes the spectral components.

3. **Updating Visualizations**:
- Each time new readings are processed, the visualizations are updated to reflect changes in the EEG data and cognitive state.

4. **Caching**:
- If caching is enabled, the reading data and cognitive states are stored in Redis for later analysis.

5. **Continuous Monitoring**:
- Monitoring continues until interrupted manually or by an error.

### Requirements:
- This script requires an environment configured to work with EEG devices and the necessary libraries, including `MNE`, `Matplotlib`, and `Redis` for caching.

### Remarks:
- This script offers a real-time solution for monitoring brain activity, processing EEG data and generating dynamic visualizations that can be useful for neuroscience, neurofeedback, or brain-computer interface (BCI) applications.


### Frontend

### src/components/common/

### `Layout.tsx`

The `Layout.tsx` file defines the overall layout of the application, using the Material-UI design system. This component establishes the structure of the user interface which includes a top navigation bar (`AppBar`), a side menu (`Drawer`), and a main area where the dynamic content of the application is rendered. It is a responsive application layout that adapts to mobile and desktop devices.

### Main Components:

**Navigation Bar (`AppBar`)**:
- The top bar contains a menu icon (hamburger) for mobile devices and a title indicating the name of the application: *EEG Learning System*.

**Side Menu (`Drawer`)**:
- The side menu contains several navigation options:
- *Dashboard*: Access to the main panel of the application.
- *Monitoring*: Access to the real-time monitoring module.
- *Testing*: Access to the adaptive testing module.
- This menu is responsive, meaning that on small screens (mobiles), the menu is displayed as a slide-out (temporary) panel, while on large screens (desktops) it is displayed as a fixed (permanent) panel.

**Main Content Area**:
- The main area dynamically adjusts to take up the remaining screen space and renders the child components passed through the `children` property. This allows the content to vary depending on the section selected in the side menu.

### Features and Functionality:

- **Responsive Side Menu**:
- The side menu adapts depending on the screen size:
- On mobile devices, the menu is temporary and can be opened or closed using a menu icon.
- On desktop devices, the menu is permanent and is displayed at all times on the left side of the screen.

- **Dynamic Navigation**:
- The component uses `useNavigate` from `react-router-dom` to navigate between different sections of the app. When clicking on items in the side menu, the user is redirected to the corresponding routes (`/`, `/monitoring`, `/testing`).

- **Material-UI Styles**:
- Material-UI components are used to ensure a modern and consistent look and feel. The responsive design system ensures that the interface is suitable for both mobile and desktop.

### Properties:
- `children`: This property receives the components that should be rendered within the main area (`Box`), allowing the layout to be flexible and reusable in different parts of the app.

### Workflow:

1. **Layout Initialization**:
- The component starts by setting up the navigation bar and the side menu.
- The menu contains elements that allow navigation between the dashboard, monitoring, and testing.

2. **Menu Interaction**:
- The user can interact with the side menu to navigate between different sections of the application. The menu items are bound to specific routes.

3. **Layout Responsiveness**:
- The side menu changes behavior depending on the screen size: it is a temporary menu on mobile and a permanent one on desktop.

4. **Content Rendering**:
- The content is rendered inside the main area (`Box`) using the child components provided in the `children` property.

### Dependencies:
- **Material-UI**: Uses Material-UI components like `Box`, `AppBar`, `Drawer`, `List`, `Typography`, etc., to create an attractive and functional user interface.
- **React Router**: Uses `useNavigate` from `react-router-dom` to handle navigation within the app.

### Notes:
This `Layout.tsx` component provides a solid framework for the app's user interface, being flexible and easy to use in different contexts. Its responsive design improves the user experience on both mobile and desktop devices.


### src/components/Dashboard/

### `DeviceStatus.tsx`

# Component to Display EEG Device Status

The `DeviceStatus.tsx` file defines a component that displays the connection status of an EEG device in real time. The component periodically queries the server to get the status of the device and displays information about the connection, signal quality, and device details. It also allows the user to connect the device if it is not connected.

### Main Components:

**Device Status Queries**:
- Uses `useQuery` from `@tanstack/react-query` to get the device status via the `eegApi.getDeviceStatus` API. The query is updated every 5 seconds (`refetchInterval: 5000`).

**Device Connection**:
- If the device is not connected, a button to connect the device is displayed. When the button is clicked, the connection is attempted to be established using `eegApi.connectDevice('mock')` (the device type can be replaced by the actual device type).
- During the connection process, a loading indicator (`CircularProgress`) is shown.

**Status Indicators**:
- **Connection Status**: Displays a green *Chip* if the device is connected, or a red one if it is disconnected.
- **Device Information**: If the device is connected, details of the device such as model, serial number, etc. are shown.
- **Signal Quality**: Displays the signal quality of each EEG channel with a circular progress, representing a percentage of signal quality.

**Error Handling**:
- If an error occurs while getting the device status, an error message is shown with a Material-UI `Alert`.

### Features and Functionality:

- **Periodic Update**:
- The device status is updated every 5 seconds to maintain real-time information, using the `useQuery` hook.

- **User Interaction**:
- If the device is offline, the user can attempt to connect it using a button that displays a "Connect Device" message. This button is disabled while the connection is being made.

- **Signal Quality Display**:
- The signal quality of each EEG channel is represented by a circular indicator that displays the percentage of signal quality on each channel.

### Properties:

- **`status`**: Information about the device status, including whether it is connected, device details, and signal quality.
- **`isLoading`**: A status indicating whether the query is loading data.
- **`error`**: A status indicating whether an error occurred while getting the device status data.
- **`refetch`**: Function that allows manually updating the device status.

### Workflow:

1. **Querying Device Status**:
- When rendering the component, a query is made to the server to get the device status. This query is automatically updated every 5 seconds.

2. **Device Connection**:
- If the device is not connected, the component provides a button to attempt to connect the device. The loading status is handled by the `connecting` state.

3. **Status Display**:
- Whether the device is connected or not is displayed with a status *Chip*.
- If connected, device details and signal quality are presented for each EEG channel.

4. **Error Handling**:
- If an error occurs when querying the device status, an error message is displayed.

### Dependencies:
- **@tanstack/react-query**: For handling queries and automatic updates of the device status.
- **Material-UI**: Used for building the user interface, including components such as `Box`, `Button`, `CircularProgress`, `Alert`, `Chip`, etc.
- **Custom API (`eegApi`)**: Used to interact with the backend services that manage the EEG device.

### Remarks:
This component provides an interactive and efficient way to monitor and manage the connection of an EEG device, offering a fluid and well-structured user experience. It updates in real-time and handles both the connection and signal quality visually.


### `index.tsx`

# Dashboard Component

The `index.tsx` file defines the main Dashboard component in the user interface. This component organizes and presents different modules of information,
such as EEG device status, cognitive metrics, recent sessions, and a list of students. It uses Material-UI for layout and visual styling.

### Component Structure:

The Dashboard is divided into a Grid that organizes elements into different blocks, using `Paper` to encapsulate each component within a styled container.

The modules presented are:

**DeviceStatus**: Displays the status of the EEG device, including connection and signal quality (see `DeviceStatus.tsx` component).
**CognitiveMetrics**: Displays cognitive metrics related to brain activity, such as attention, stress, and other indicators (see `CognitiveMetrics.tsx` component).
**RecentSessions**: Presents a summary of recent EEG sessions, displaying relevant information about tests and results (see `RecentSessions.tsx` component).
**StudentList**: Displays a list of students associated with EEG sessions, allowing you to track their performance and progress (see `StudentList.tsx` component).

### Imported Components:

- **Grid**: Used to create a flexible grid that adapts the layout based on the screen size.
- **Paper**: A stylized container that adds a white background and shadow to elements, used here to contain each section of the dashboard.
- **Typography**: Used to display titles and text in a suitable format.

### Workflow:

1. **Grid Organization**:
- The layout uses the Material-UI grid system (`Grid container`) to organize the different sections of the Dashboard into rows and columns. Elements are arranged as follows:
- **First Row**: `Dashboard` title.
- **Second Row**: `DeviceStatus` and `CognitiveMetrics` modules in two columns.
- **Third Row**: `RecentSessions` and `StudentList` modules in a 3:1 (8/12 and 4/12) configuration.

2. **Components Within the Dashboard**:
- The `DeviceStatus`, `CognitiveMetrics`, `RecentSessions`, and `StudentList` modules are presented within `Paper` containers with a `p: 2` spacing that adds internal padding.

3. **Responsiveness**:
- The grid uses the Material-UI breakpoint system to make the layout responsive:
- On small screens (`xs`), the modules take up 100% of the width.
- On medium (`md`) screens, modules are rearranged into a 2-column layout, where `DeviceStatus` and `CognitiveMetrics` each take up half the screen, and `RecentSessions` and `StudentList`
 are displayed in a 2/3 and 1/3 configuration, respectively.

### Purpose:

This component acts as a container for the main dashboard interface of an EEG monitoring system, allowing users to access key information in a structured and easy-to-view manner. It integrates with other components such as `DeviceStatus`, `CognitiveMetrics`, `RecentSessions`, and `StudentList` to provide a comprehensive view of system status and performance.


### src/components/Monitoring/

### `BrainwaveChart.tsx`

# Brainwave Chart Component

The `BrainwaveChart.tsx` file defines an interactive chart component that displays EEG brainwave activity in real time, using the `chart.js` library to render line graphs.
The chart displays the amplitude of the brainwaves over time for each EEG channel, dynamically updating with data provided from the global state of the application.

### Component Structure:

- **Chart.js**: Used to represent the brainwave data in a line graph. It is configured to display time on the X-axis (in seconds) and the amplitude of the EEG signal on the Y-axis.
- **Global State (useMonitoringStore)**: The component accesses the global state of the EEG readings through the `useMonitoringStore` hook. This hook provides the data for the EEG signal readings.
- **Chart Ref (useRef)**: `useRef` is used to maintain a reference to the chart object and update it when the data changes.

### Data Flow Description:

1. **EEG Readings**: Data comes from the global state (`useMonitoringStore`) and is mapped to create a dataset for each EEG channel. Each channel is displayed with a different color on the chart.

2. **Chart Data**: Data is structured as a set of points (x, y), where `x` is the time in seconds (calculated with a sampling interval of 250 Hz) and `y` is the amplitude of the signal at that time.

3. **Chart Rendering**: Using `react-chartjs-2`, the chart is rendered with the `options` settings, which define the appearance, scales, and plugins of the chart, such as title and legend.

### Chart Settings (Options):

- **Scales**:
- The X-axis represents time in seconds, with an interval of 4 ms (250 Hz).
- The Y-axis represents the amplitude of the EEG signal.

- **Plugins**:
- **Legend**: The legend is positioned at the top.
- **Title**: A title is displayed at the top of the graph, "EEG Brainwave Activity".

- **Animation**: Animation is disabled (`duration: 0`) to prevent the graph from being redrawn in an animated fashion when it is updated.

### Chart Update:

The graph is updated whenever the EEG signal readings change. This is achieved by the `useEffect` hook, which ensures that the graph is updated without animation whenever the reading data changes.

### Purpose:

The main purpose of this component is to provide real-time visualization of EEG signals for brain activity monitoring. By displaying brain waves over time, users can observe the behavior of different 
EEG channels and detect patterns or abnormalities in brain activity.


### `index.tsx`

# Real-Time Monitoring Component

The `index.tsx` file defines the main component of the real-time monitoring page, where various aspects of the users' brain activity and cognitive state are visualized. The component manages the visualization of EEG signal quality data, brain waves, and cognitive state in real time.

### Component Structure:

- **MUI Grid**: Material-UI's `Grid` is used to organize the different content blocks of the page into a flexible grid layout.
- **Global State Hooks (useMonitoringStore)**: The `useMonitoringStore` hook is used to control the start and stop of real-time monitoring of EEG signals.
- **Side Effect (useEffect)**: Monitoring is started when the component is mounted and stopped when the component is unmounted, using the `useEffect` hook.

### Component Functionality:

**Start Monitoring**: When the component is mounted, the `startMonitoring` function is called to start real-time EEG data collection.

**Stop Monitoring**: When the component is unmounted, the `stopMonitoring` function is called to stop data collection and free up resources.

**Data Visualization**: Within the grid, several components are rendered that display information related to the EEG signal, cognitive state, and brain waves.

### Rendered Components:

- **SignalQualityIndicator**: Displays an indicator of the EEG signal quality, allowing users to monitor whether the signal quality is adequate for accurate analysis.

- **BrainwaveChart**: A chart that visualizes brainwave activity in real-time, using the EEG data to generate a line graph.

- **CognitiveStateMonitor**: Monitors and visualizes the user's cognitive state, providing information about their attention and level of cognitive challenge based on EEG data.

### Purpose:

The purpose of this component is to provide a real-time monitoring interface where users can observe and analyze EEG signals and cognitive state. Constant monitoring allows for detecting patterns in brain activity and adjusting cognitive testing or the learning environment based on these patterns.




### src/services/

### `api.ts`

# API Service for EEG System

The `api.ts` file contains configuration and functions related to frontend interactions with the API. It uses `axios` to make HTTP requests to the API that handles EEG devices, students, test sessions, and real-time reading processing.

### Code Structure:

- **Axios Configuration**: An instance of `axios` is created with a base URL and a JSON content header. The API base URL is configured using the `VITE_API_URL` environment variable or by default is set to `http://localhost:8000`.

- **API Functions**: Several functions are defined that are grouped into different functional areas, such as managing devices, students, test sessions, and processing EEG readings.

### API Functions:

#### Device Management

- **connectDevice**: Establishes a connection to the EEG device specified by `deviceType`. Makes a `POST` request to the `/device/connect/{deviceType}` endpoint.

- **getDeviceStatus**: Gets the current status of the EEG device, by querying the `/device/status` endpoint.

#### Student Management

- **createStudent**: Creates a new student in the system with the provided data, by making a `POST` request to the `/students` endpoint.

- **getStudentSessions**: Gets the test sessions associated with a particular student using their `studentId`, by querying the `/students/{studentId}/sessions` endpoint.

#### Real-Time Processing

- **processReading**: Sends an EEG reading for processing. The response includes the cognitive state and difficulty setting, by making a `POST` request to the `/process/reading` endpoint.

#### Test Session Management

- **startTestSession**: Starts a test session for a student in a specific subject. Makes a `POST` request to the `/sessions/start` endpoint with the `studentId` and `subject` of the session.

- **endTestSession**: Ends a test session using the `sessionId`, making a `POST` request to the `/sessions/{sessionId}/end` endpoint.

### Purpose:

The purpose of this file is to centralize interactions with the API, providing clear functions for handling EEG devices, students, and test sessions, as well as for processing EEG readings in real time. This file is essential for connecting the frontend with the backend logic of the EEG monitoring and testing system.




### src/store/

### `monitoring.ts`

# Real-Time Monitoring State Management

The `monitoring.ts` file uses the `zustand` library to create a store that handles the state related to real-time monitoring of EEG readings and associated cognitive states. This store manages EEG readings, cognitive states, and provides functions to start and stop monitoring, as well as add new readings and cognitive states.

### Code Structure

The store uses `zustand` to manage the monitoring state. This state includes EEG readings (`readings`), cognitive states (`cognitiveStates`), and an indicator of whether monitoring is active (`isMonitoring`). In addition, it handles a monitoring interval and possible errors.

### Monitoring State:

- **readings**: An array of `EEGReading` objects containing the EEG readings received in real time.
- **cognitiveStates**: An array of `CognitiveState` objects containing the cognitive states processed from the EEG readings.
- **isMonitoring**: A boolean indicating whether monitoring is active or not.
- **error**: A string containing the error if one occurs during processing of the readings.

### Store Functions:

#### startMonitoring

Starts real-time monitoring. If monitoring is already active, it does nothing. Otherwise, it starts taking simulated EEG readings at a frequency of 250Hz (a 4ms interval). Each reading is processed by sending it to the API to get the corresponding cognitive state. The function uses `setInterval` to simulate the continuous stream of readings.

#### stopMonitoring

Stops real-time monitoring. If there is an active monitoring interval, it clears it using `clearInterval`.

#### addReading

Adds a new EEG reading to the store state. Readings are stored in an array, keeping only the last 3 seconds of data (750 readings, given the 4ms interval).

#### addCognitiveState

Adds a new cognitive state to the store state. Cognitive states are stored in an array, keeping only the last 100 states.

### Purpose:

The purpose of this file is to manage the state of real-time monitoring, including EEG readings and cognitive states. It uses `zustand` to provide a shared state that can be used by frontend components to display real-time readings, cognitive states, and other related metrics. This file is essential for managing the dynamic state of EEG readings and cognitive states within the real-time monitoring system.




### src/types/

### `eeg.ts` 

# Data Types for EEG Readings, Cognitive State, and Test Sessions

## Overview

The `eeg.ts` file defines the TypeScript interfaces used in the system to handle data related to EEG readings, cognitive states, test questions, test sessions,
and students. These interfaces are essential to structure and manage information within the application.

### Defined Interfaces

#### EEGReading

Represents an EEG reading taken from a device. Each reading contains information about the values ​​of the different monitored brain areas and their quality.

- **id**: Unique identifier of the reading.
- **timestamp**: Timestamp indicating when the reading was taken.
- **channels**: An object containing the values ​​of the EEG channels. The keys are the names of the channels (e.g. 'Fz', 'Cz', etc.) and the values ​​are the amplitude data on that channel.
- **quality** (optional): A numeric value indicating the quality of the EEG signal.

#### CognitiveState

Represents the cognitive state of a student based on EEG readings. Contains different metrics that help assess attention, engagement, cognitive load, and fatigue.

- **attention**: A value between 0 and 1 indicating the student's level of attention.
- **engagement**: A value between 0 and 1 indicating the student's level of engagement.
- **cognitive_load**: A value between 0 and 1 indicating the student's level of cognitive load.
- **fatigue**: A value between 0 and 1 indicating the student's level of fatigue.

#### TestQuestion

Represents a test question that can be asked to a student during a test session. Each question contains details such as the content of the question, its difficulty, and the answer options.

- **id**: Unique identifier for the question.
- **content**: The text of the question.
- **difficulty**: A numeric value indicating the difficulty of the question.
- **subject**: The topic or subject to which the question belongs.
- **topic**: The specific topic within the subject to which the question belongs.
- **options**: An array of answer options for the question.

#### TestSession

Represents a student's test session. Each session includes a set of answered questions and the cognitive states during the test.

- **id**: Unique identifier for the session.
- **student_id**: Identifier of the student taking the test.
- **start_time**: Timestamp indicating when the session started.
- **end_time** (optional): Timestamp indicating when the session ended.
- **questions_asked**: An array of ids for the questions that were asked during the session.
- **cognitive_states**: An array of `CognitiveState` objects representing the student's cognitive state during the session.
- **final_score** (optional): The final score obtained by the student in the session.

#### Student

Represents a student in the system. Contains basic information about the student and baseline metrics that can be used to assess their progress.

- **id**: Unique identifier for the student.
- **name**: Name of the student.
- **age**: Age of the student.
- **grade_level**: Grade level or course of the student.
- **baseline_metrics** (optional): An object containing the student's baseline metrics, such as average attention, engagement, etc.

### Purpose

The `eeg.ts` file defines the interfaces used to structure data related to EEG monitoring, cognitive assessment, and test session management. These interfaces ensure that
data is consistent and easy to manage within the application, allowing for an efficient flow of information between components and the API. These interfaces are critical for the system to
 process and manage EEG data, assessing cognitive performance and test sessions effectively.




### src/

### `App.tsx`

# Main Application Component

The `App.tsx` file is the root component of the application, which manages the application configuration, navigation routes, and the global theme. It uses React Router for navigation between different views and `React Query` for asynchronous data management. Additionally, it applies a global theme using Material-UI.

### Main Functionality

**Route Management**:
- Uses `BrowserRouter`, `Routes`, and `Route` from `react-router-dom` to manage navigation between pages in the application.
- Defines three main routes:
- **`/`**: Route that displays the `Dashboard` component.
- **`/monitoring`**: Route that displays the `Monitoring` component.
- **`/testing`**: Route that displays the `Testing` component.

**React Query Provider**:
- Uses `QueryClientProvider` to provide a query client (`queryClient`) to all components of the application. This client allows for efficient handling of data requests and caching.
- The application uses `@tanstack/react-query` for handling queries and real-time data updates.

**Theme Configuration**:
- Uses the Material-UI `ThemeProvider` component to wrap the application in a custom theme (`theme`).
- The `CssBaseline` property applies a set of basic styles to ensure that the application has a consistent appearance across different browsers.

**Global Layout**:
- Uses a `Layout` component that acts as a common container for all pages. This component can include a navigation bar, a footer, or other common elements in the user interface.

### Code Structure

- **`QueryClientProvider`**: Provides React Query functionality to make data requests and manage query state.
- **`ThemeProvider` and `CssBaseline`**: Configure the global theme of the application to ensure that the entire user interface follows a consistent style.
- **`BrowserRouter`**: Enables single page navigation (SPA) within the application.
- **`Routes` and `Route`**: Define the application routes and assign components to each route.

### Defined Routes

- **`/` (Dashboard)**: Displays the main dashboard of the application.
- **`/monitoring` (Monitoring)**: Displays real-time monitoring of EEG data.
- **`/testing` (Testing)**: Displays the testing section for students.

### Purpose

The `App.tsx` file configures global aspects of the application, including routing, asynchronous data management, and consistent theme application. This component serves
as the foundation for navigation and structuring of the application as a whole, allowing other components to easily integrate with the global configuration. This file is essential
 to the structure of the application, serving as the entry point and global configuration for all components and functionality within the app.




### `package-lock.json`

The `package-lock.json` file is an automatically generated file in projects using Node.js and the `npm` package manager. This file is intended to ensure that the project's dependencies are installed consistently
across all environments, by maintaining exact versions of the dependencies and their transitive dependencies. It is an essential component to ensure that the project is replicable and functional, no matter where or when it is installed.

### Core Feature

- **Dependency Version Locking**:
`package-lock.json` ensures that exact versions of all dependencies and subdependencies are installed consistently, regardless of any updates that have been released to the `npm` registry. This is crucial to avoid incompatibilities and ensure that the project runs the same way across all environments.

- **Improved Performance**:
This file allows `npm` to perform faster and more efficient installations, as it does not have to resolve the dependency hierarchy every time the `npm install` command is run. Instead, `npm` can simply follow the dependency graph already resolved in `package-lock.json`.

- **Transient Dependency Integration**:
In addition to the direct dependencies defined in `package.json`, `package-lock.json` also includes information about transitive dependencies (i.e. dependencies on dependencies). This helps to keep track of the entire dependency tree structure of the project.

- **Synchronization Between Development Teams**:
When multiple developers are working on the same project, `package-lock.json` helps to ensure that everyone is using the same versions of dependencies, which eliminates problems arising from differences in development environments.

### Common Structure

A `package-lock.json` file contains several key sections:

**`lockfileVersion`**: Version of the lockfile format.
**`dependencies`**: An object that maps each dependency package to the exact set of versions that should be installed.
**`devDependencies`**: Similar to `dependencies`, but for dependencies needed only in the development environment.
**`engines`**: Defines the version of Node.js and other environments needed to run the project.
**`resolved`**: The URL from where each dependency should be downloaded.
**`integrity`**: A hash that ensures the package has not been modified since it was published.

### Importance

- **Consistency**: Ensures that all developers and CI/CD systems work with the same versions of dependencies.
- **Security**: Facilitates auditing of dependencies for security vulnerabilities, as it has accurate information about each installed version.
- **Better Version Management**: Helps developers maintain control over the exact versions of each package and subpackage.

### Considerations

- **Do not modify manually**: Although it is possible to modify `package-lock.json`, it is not recommended to do so manually. Modifications should be managed through `npm install` or `npm update`.
- **Version Control**: This file should be included in version control (`git`), as it is necessary to reproduce the exact dependency environment on any machine running the project.



### Json files installed on the frontend

### `package.json`

The `package.json` file is essential in Node.js or JavaScript projects, as it manages project configuration, dependencies, and scripts. It contains key information such as:

- **`name`**: Project name.
- **`version`**: Project version.
- **`scripts`**: Custom commands to run common tasks (e.g. `start`, `test`, `build`).
- **`dependencies`**: Libraries required for the project to work.
- **`devDependencies`**: Development-only dependencies.
- **`engines`**: Minimum Node.js version required.
- **`repository`**: Information about the code repository.

This file allows you to manage dependencies, automate tasks with scripts, and ensure project reproducibility in different environments.



### scripts located in the main branch of the project

### `dev.sh`

The `dev.sh` file is a Bash script that automates the setup of the development environment. It performs the following tasks:

**Starts development services** with Docker using `docker-compose`.
**Installs frontend and backend project dependencies.
**Runs database migrations** using Alembic on the backend.

### `start_all.sh`

# start_all.sh Script

This script automates the setup and startup process for both development and production environments. It ensures that all services are up and running, installs necessary dependencies, applies database migrations, and runs tests if needed.

## Steps

1. **Start the Development Services**
 It starts the development services defined in `docker-compose.yml` and `docker-compose.dev.yml`.

2. **Install Dependencies**
 It installs the necessary dependencies for both the frontend (via `npm install`) and the backend (via `poetry install`).

3. **Run Database Migrations**
 It applies any pending database migrations using `alembic` to keep the database schema up-to-date.

4. **Run Tests**
 It runs the tests in the specified folder using `pytest` (adjust the path to your test folder).

5. **Start Production Services**
 It starts the production services as defined in `docker-compose.yml`.

6. **Wait for Services to Be Ready**
 It waits for the services to become healthy and confirms that the backend services are ready by running a migration check.

7. **Completion Message**
 After completing all steps, a message is displayed confirming that the environment is ready and services are running.



 ### `start.sh`

The `start.sh` file is a Bash script used to start services in production. It performs the following actions:

**Starts services** in production using `docker-compose`.
**Waits for services to be healthy** before proceeding.
**Runs database migrations** on the backend.



### tests located in the main branch of the project

### `test_eeg_processor.py`

# Tests for Processing EEG Readings and Cognitive State

The file `test_eeg_processor.py` contains unit tests for the `EEGProcessor` class, which is responsible for processing EEG readings and assessing cognitive state. It uses **pytest** and **pytest-asyncio** to
run asynchronous tests. The tests ensure that the system's processing and difficulty adjustment functions work correctly, covering both success and failure cases.

### Test Functions

#### test_process_reading

Verifies that processing an EEG reading results in a valid cognitive state with values ​​in the expected range (0 to 1) for indicators of attention, engagement, cognitive load, and fatigue.

#### test_calibration

Simulates processing enough EEG readings to complete the calibration process, verifying that the processor is calibrated correctly and has reference values.

#### test_difficulty_adjustment

Verifies that the difficulty adjustment, based on the processed readings, is within the allowed range (-1 to 1) after the calibration process has completed.

#### test_invalid_reading

Tests error handling by ensuring that the system throws a `ProcessingError` exception when an invalid or null reading is passed to the processor.

### Purpose

The `test_eeg_processor.py` file ensures that the EEG processing, calibration, and difficulty adjustment logic works as expected under different conditions. It helps verify the integrity of the system and its ability to
handle valid and invalid inputs. This file is crucial to ensure that the system can correctly process EEG readings and dynamically adjust the difficulty of tests based on the student's cognitive state.



### `.gitignore` file in the main branch of the project

## Purposes

**Avoid unnecessary files** Files like node_modules, build files, or IDE configurations (like .vscode or .idea) should not be part of the repository.
**Protect sensitive files** Configuration files that contain credentials or sensitive information, like .env, should also be ignored.
**Keep the repository clean** This helps the repository contain only the files essential for the project to function.

### `docker-compose.dev.yml` file in the main branch of the project

# Configuration for the Development Environment

The `docker-compose.dev.yml` file defines the services needed for the application development environment using Docker Compose.
It includes configurations for the backend, frontend, PostgreSQL database, and Redis, making local development and testing easier.

## Services

- **backend**: Configures the backend service with Uvicorn and PostgreSQL.
- **frontend**: Configures the frontend service with React in development mode.
- **db**: Container for the PostgreSQL database.
- **redis**: Container for Redis, used for caching.

## Features

- **Local Development**: Allows running development services in Docker containers.
- **Volumes**: Syncs local changes with containers.
- **Ports**: Maps local ports (8000 for backend, 3000 for frontend, 5432 for database, 6379 for Redis).

This file provides a complete environment for local development and testing.



### `docker-compose.yml` file in the main branch of the project

# Configuration for Production Environment

The `docker-compose.yml` file defines the services required to run the application in a production environment. It uses Docker Compose to configure the backend,
PostgreSQL database and Redis, along with their respective network configurations and persistent volumes.

## Services

- **backend**: Runs the backend service with Uvicorn, configured for production and connected to PostgreSQL and Redis.
- **db**: PostgreSQL database container, with health configuration and persistent volumes.
- **redis**: Redis container, used for caching, with health configuration.

## Features

- **Production Environment**: Configured with environment variables and services in production.
- **Networks and Volumes**: Services are connected to a shared network (`eeg_network`) and use persistent volumes for PostgreSQL and Redis.
- **Health Checks**: Includes health checks to ensure services are running correctly.
- **Ports**: Maps local ports for the backend (8000), PostgreSQL (5432), and Redis (6379).

This file makes it easy to configure and deploy essential services in a production environment.




### `egg_processor.py` file in the main branch of the project

# Processing EEG Readings and Determining Cognitive State

The `eeg_processor.py` file contains the implementation of an EEG data processor used to assess a student's cognitive state. Through the collection and analysis of EEG readings, the processor
calculates key indicators such as attention, engagement, cognitive load, and fatigue. This system is designed to calibrate itself from the initial readings and then adjust the difficulty of tasks based on the student's cognitive state.

## Defined Classes

### **BrainwaveType**
Lists the types of brain waves and their corresponding frequency ranges:
- **DELTA**: Deep sleep (0.5 - 4 Hz)
- **THETA**: Drowsiness/meditation (4 - 8 Hz)
- **ALPHA**: Relaxed awareness (8 - 13 Hz)
- **BETA**: Active thinking (13 - 30 Hz)
- **GAMMA**: Advanced cognitive processing (30 - 100 Hz)

### **EEGReading**
Represents an EEG reading, containing a `timestamp` and a set of brain channel data.
- **timestamp**: Date and time of the reading.
- **channels**: Amplitude data for each EEG channel (e.g., 'Fz', 'Cz').

### **CognitiveState**
Stores the current cognitive state of a student:
- **attention**: Level of attention (0 - 1).
- **engagement**: Level of engagement (0 - 1).
- **cognitive_load**: Level of cognitive load (0 - 1).
- **fatigue**: Level of fatigue (0 - 1).

### **EEGProcessor**
Main class that processes EEG readings and determines cognitive state:
- **process_reading()**: Processes a new EEG reading and updates the cognitive state.
- **_calibrate()**: Calibrates the system with the first readings.
- **_update_cognitive_state()**: Updates the cognitive state based on recent data.
- **get_difficulty_adjustment()**: Calculates the recommended difficulty adjustment based on the cognitive state.

## Features

- **Real-Time Processing**: EEG readings are processed continuously to assess cognitive status.
- **Automatic Calibration**: Calibration is performed at the beginning using the first readings to establish baseline values.
- **Difficulty Adjustment**: The system adjusts the difficulty of tasks based on cognitive status, helping to keep the learner in their "sweet spot".
- **Brainwave Analysis**: Different frequency bands are used to calculate attention, engagement, and cognitive load.

## Usage

The `eeg_processor.py` file can be run as a standalone script to simulate processing EEG readings and display cognitive status and recommended difficulty settings every 100 readings.





###### How the Project Works ########

1. **EEG Signal Capture**: The EEG device captures the student's brain signals while performing the test or assignment.
2. **Data Processing**: The raw EEG data is processed to identify the student's attention, effort level, and stress.
3. **Cognitive Analysis**: How the student is performing in terms of concentration and cognitive challenge is assessed using the brain analysis modules.
4. **Dynamic Difficulty Adjustment**: Based on the cognitive state, the system adjusts the test questions. If a student fails to answer a difficult question correctly, the system lowers the difficulty to help the student regain confidence.
5. **Feedback and Storage**: The test results and EEG analyses are stored and can be referenced for future tests or adjustments to the learning plan.

## Future Improvements
- **Expanding the question base**: Including more adaptive questions and increasing the variety of content for different types of students.
- **Advanced predictive analytics**: Incorporating more sophisticated models to predict student performance based on long-term brain activity patterns.
- **Visual interface**: Developing a user interface where students and educators can monitor cognitive performance and test results in real time.
